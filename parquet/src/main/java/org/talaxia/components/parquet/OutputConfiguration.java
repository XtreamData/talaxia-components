package org.talaxia.components.parquet;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;
import org.talend.sdk.component.api.configuration.Option;
import org.talend.sdk.component.api.configuration.constraint.Max;
import org.talend.sdk.component.api.configuration.constraint.Min;
import org.talend.sdk.component.api.configuration.constraint.Required;
import org.talend.sdk.component.api.configuration.ui.DefaultValue;
import org.talend.sdk.component.api.configuration.ui.layout.GridLayout;
import org.talend.sdk.component.api.configuration.ui.widget.Structure;
import org.talend.sdk.component.api.meta.Documentation;

/** Parquet Output's settings. */
@GridLayout(names = GridLayout.FormType.MAIN,
        value = {@GridLayout.Row("file"), @GridLayout.Row("compression"), @GridLayout.Row("ifExists"), @GridLayout.Row("createFolder"), @GridLayout.Row("schema")})
@GridLayout(names = GridLayout.FormType.ADVANCED,
        value = {@GridLayout.Row("timestampUnit"), @GridLayout.Row("decimalOverflow"), @GridLayout.Row("rowGroupSizeMb"), @GridLayout.Row("pageSizeKb"),
            @GridLayout.Row("dictionary")})
public class OutputConfiguration implements Serializable {

    private static final long serialVersionUID = 1L;

    @Option
    @Required
    @Documentation("The Parquet file to write.")
    private String file;

    @Option
    @DefaultValue("SNAPPY")
    @Documentation("How the file is compressed.")
    private Compression compression = Compression.SNAPPY;

    @Option
    @DefaultValue("NUMBERED")
    @Documentation("When the file is there already: keep it and write a numbered new file (sales_1.parquet), delete it and write a new one, or stop.")
    private IfExists ifExists = IfExists.NUMBERED;

    @Option
    @DefaultValue("true")
    @Documentation("Create the file's folder when it does not exist.")
    private boolean createFolder = true;

    @Option
    @DefaultValue("MILLIS")
    @Documentation("The unit of timestamps (Date columns whose pattern has a time).")
    private TimestampUnit timestampUnit = TimestampUnit.MILLIS;

    @Option
    @DefaultValue("ERROR")
    @Documentation("A decimal with more digits after the point than its column's Precision: stop, or round it (half up).")
    private DecimalOverflow decimalOverflow = DecimalOverflow.ERROR;

    @Option
    @Min(1)
    @Max(2047)
    @DefaultValue("128")
    @Documentation("The size of a row group, in megabytes.")
    private int rowGroupSizeMb = 128;

    @Option
    @Min(1)
    @Max(1048576)
    @DefaultValue("1024")
    @Documentation("The size of a page, in kilobytes.")
    private int pageSizeKb = 1024;

    @Option
    @DefaultValue("true")
    @Documentation("Use dictionary encoding (smaller files when values repeat).")
    private boolean dictionary = true;

    @Option
    @Structure(type = Structure.Type.OUT)
    @Documentation("The schema: the columns to write.")
    private List<Column> schema = new ArrayList<>();

    public String getFile() {
        return file;
    }

    public void setFile(String file) {
        this.file = file;
    }

    public Compression getCompression() {
        return compression;
    }

    public void setCompression(Compression compression) {
        this.compression = compression;
    }

    public IfExists getIfExists() {
        return ifExists;
    }

    public void setIfExists(IfExists ifExists) {
        this.ifExists = ifExists;
    }

    public boolean isCreateFolder() {
        return createFolder;
    }

    public void setCreateFolder(boolean createFolder) {
        this.createFolder = createFolder;
    }

    public TimestampUnit getTimestampUnit() {
        return timestampUnit;
    }

    public void setTimestampUnit(TimestampUnit timestampUnit) {
        this.timestampUnit = timestampUnit;
    }

    public DecimalOverflow getDecimalOverflow() {
        return decimalOverflow;
    }

    public void setDecimalOverflow(DecimalOverflow decimalOverflow) {
        this.decimalOverflow = decimalOverflow;
    }

    public int getRowGroupSizeMb() {
        return rowGroupSizeMb;
    }

    public void setRowGroupSizeMb(int rowGroupSizeMb) {
        this.rowGroupSizeMb = rowGroupSizeMb;
    }

    public int getPageSizeKb() {
        return pageSizeKb;
    }

    public void setPageSizeKb(int pageSizeKb) {
        this.pageSizeKb = pageSizeKb;
    }

    public boolean isDictionary() {
        return dictionary;
    }

    public void setDictionary(boolean dictionary) {
        this.dictionary = dictionary;
    }

    public List<Column> getSchema() {
        return schema;
    }

    public void setSchema(List<Column> schema) {
        this.schema = schema;
    }
}
