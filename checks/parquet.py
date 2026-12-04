#!/usr/bin/env python3
"""End-to-end checks of the Parquet components against a running Talaxia Web Studio: the package is installed, then
jobs write and read Parquet files on its Job Engine. See studio.py for the settings; besides:

    TALAXIA_FILES   a folder the Job Engine writes in and this machine reads (default /tmp/tlx); it must be in the
                    studio's talaxia.files.roots for Read columns from file

    python3 checks/parquet.py <talaxia-parquet-x.y.z.tcp>

With pyarrow installed, the files written are also read by pyarrow (an independent reader).
"""
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

FILES = os.environ.get("TALAXIA_FILES", "/tmp/tlx")
HERE = os.path.dirname(os.path.abspath(__file__))


def main(tcp):
    s.sign_in()
    p = s.install(tcp)
    s.check(set(p["components"]) == {"tFileInputParquet", "tFileOutputParquet"}, f"installed {p['id']} {p['version']}")
    cat = s.catalog()
    vi, vo = cat["tFileInputParquet"]["version"], cat["tFileOutputParquet"]["version"]
    ff, lr, tj = (cat[t]["version"] for t in ("tFixedFlowInput", "tLogRow", "tJava"))
    pid = s.project()
    n = str(int(time.time()))
    d = os.path.join(FILES, "parquet-check-" + n)
    os.makedirs(d, exist_ok=True)
    os.chmod(d, 0o777)

    cols = [{"name": "id", "type": "Integer"}, {"name": "name", "type": "String"},
            {"name": "amount", "type": "BigDecimal", "length": 10, "precision": 2},
            {"name": "big", "type": "BigDecimal", "length": 30, "precision": 4},
            {"name": "day", "type": "Date", "pattern": '"yyyy-MM-dd"'},
            {"name": "at", "type": "Date", "pattern": '"yyyy-MM-dd HH:mm:ss"'},
            {"name": "n", "type": "Long"}, {"name": "ok", "type": "Boolean"}, {"name": "d", "type": "Double"}]
    for c in cols:
        c["nullable"] = True
    rows = "1;Ada;12.50;-12345678901234567890.1234;2026-12-04;2026-12-04 21:15:30;9000000000;true;1.5\n2;Grace;;;;;;;"
    fixed = {"NB_ROWS": "1", "USE_SINGLEMODE": "false", "USE_INLINECONTENT": "true", "INLINECONTENT": rows, "FIELDSEPARATOR": '";"', "ROWSEPARATOR": '"\\n"'}
    out = os.path.join(d, "sales.parquet")

    def write(tag):
        j = s.job(pid, f"parquet_write_{tag}_{n}", [
            s.comp("tFixedFlowInput_1", "tFixedFlowInput", ff, fixed, {"FLOW": cols}),
            s.comp("tFileOutputParquet_1", "tFileOutputParquet", vo, {"configuration.file": json.dumps(out)}, {"FLOW": cols}),
            s.comp("tJava_1", "tJava", tj, {"CODE": 'System.out.println("FILE=" + globalMap.get("tFileOutputParquet_1_FILE_NAME"));'})],
            [s.flow("row1", "tFixedFlowInput_1", "tFileOutputParquet_1"), s.trigger("OnSubjobOk1", "SUBJOB_OK", "tFixedFlowInput_1", "tJava_1")])
        return s.run(j["id"])

    status, lines, _ = write("a")
    s.check(status == "SUCCEEDED" and lines == ["FILE=" + out], f"writes every type: {status} {lines}")
    status, lines, _ = write("b")
    s.check(status == "SUCCEEDED" and lines == ["FILE=" + os.path.join(d, "sales_1.parquet")], f"keeps the file, writes sales_1.parquet: {lines}")

    j = s.job(pid, f"parquet_read_{n}", [
        s.comp("tFileInputParquet_1", "tFileInputParquet", vi, {"configuration.file": json.dumps(out)}, {"FLOW": cols}),
        s.comp("tLogRow_1", "tLogRow", lr, {"BASIC_MODE": "true", "FIELDSEPARATOR": '"|"'}, {"FLOW": cols})],
        [s.flow("row1", "tFileInputParquet_1", "tLogRow_1")])
    status, lines, _ = s.run(j["id"])
    s.check(status == "SUCCEEDED" and lines == ["1|Ada|12.50|-12345678901234567890.1234|2026-12-04|2026-12-04 21:15:30|9000000000|true|1.5",
                                                 "2|Grace|||||||"], f"reads them back exactly: {lines}")

    try:
        import pyarrow.parquet as pq
        t = pq.read_table(out)
        r = t.to_pylist()[0]
        s.check(str(t.schema.field("amount").type) == "decimal128(10, 2)" and str(r["amount"]) == "12.50"
                and str(r["big"]) == "-12345678901234567890.1234" and str(r["day"]) == "2026-12-04",
                f"pyarrow reads the decimals and the date: {r['amount']} {r['big']} {r['day']}")
    except ImportError:
        print("skip  pyarrow is not installed: the file is not read by another tool")

    bad = [{"name": "id", "type": "Integer", "nullable": True}, {"name": "amount", "type": "BigDecimal", "nullable": True, "length": 5, "precision": 2}]
    j = s.job(pid, f"parquet_too_many_digits_{n}", [
        s.comp("tFixedFlowInput_1", "tFixedFlowInput", ff, dict(fixed, INLINECONTENT="1;12.5\n2;1234.567"), {"FLOW": bad}),
        s.comp("tFileOutputParquet_1", "tFileOutputParquet", vo, {"configuration.file": json.dumps(os.path.join(d, "bad.parquet"))}, {"FLOW": bad})],
        [s.flow("row1", "tFixedFlowInput_1", "tFileOutputParquet_1")])
    status, _, log = s.run(j["id"])
    s.check(status == "FAILED" and "row 2, column amount: the value 1234.567 has more digits after the point" in log, "a decimal that does not fit stops the job")

    # a file of another tool: decimals of every storage, nested columns as JSON; Read columns from file
    ext = os.path.join(d, "pyarrow.parquet")
    shutil.copy(os.path.join(HERE, "..", "parquet", "src", "test", "resources", "fixtures", "pyarrow.parquet"), ext)
    j = s.job(pid, f"parquet_columns_{n}", [s.comp("tFileInputParquet_1", "tFileInputParquet", vi, {"configuration.file": "context.dir + \"/pyarrow.parquet\""}, {"FLOW": []})], [],
              {"default": "Default", "names": ["Default"], "variables": [{"name": "dir", "type": "id_String", "values": {"Default": d}}]})
    r = s.call("POST", f"/api/items/{j['id']}/file-columns", {"component": "tFileInputParquet_1", "context": "Default"})
    got = {c["name"]: c for c in r.get("columns", [])}
    s.check(r.get("ok") and got.get("price", {}).get("type") == "BigDecimal" and got["price"].get("length") == 10 and got["price"].get("precision") == 2,
            f"Read columns from file: {r.get('message') or ', '.join(c['name'] + ' ' + c['type'] for c in r['columns'][:5])}")
    ext_cols = [{"name": "id", "type": "Long"}, {"name": "city", "type": "String"}, {"name": "price", "type": "BigDecimal", "length": 10, "precision": 2},
                {"name": "huge", "type": "BigDecimal", "length": 38, "precision": 6}, {"name": "tags", "type": "String"}]
    j = s.job(pid, f"parquet_read_other_{n}", [
        s.comp("tFileInputParquet_1", "tFileInputParquet", vi, {"configuration.file": json.dumps(ext), "configuration.nestedColumns": "JSON"}, {"FLOW": ext_cols}),
        s.comp("tLogRow_1", "tLogRow", lr, {"BASIC_MODE": "true", "FIELDSEPARATOR": '"|"'}, {"FLOW": ext_cols})],
        [s.flow("row1", "tFileInputParquet_1", "tLogRow_1")])
    status, lines, _ = s.run(j["id"])
    s.check(status == "SUCCEEDED" and lines[:2] == ['1|Lyon|10.50|12345678901234567890.123456|["a","b"]', "2||-3.20||[]"],
            f"reads another tool's file: {lines[:2]}")

    print(f"\n{len(s.failed)} failed" if s.failed else "\nall checks passed")
    return 1 if s.failed else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
