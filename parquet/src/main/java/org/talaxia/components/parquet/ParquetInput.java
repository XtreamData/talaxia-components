package org.talaxia.components.parquet;

import java.io.IOException;
import java.io.Serializable;
import java.math.BigDecimal;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.util.Date;
import java.util.List;
import javax.annotation.PostConstruct;
import javax.annotation.PreDestroy;
import org.talend.sdk.component.api.component.Icon;
import org.talend.sdk.component.api.component.Version;
import org.talend.sdk.component.api.configuration.Option;
import org.talend.sdk.component.api.input.Emitter;
import org.talend.sdk.component.api.input.Producer;
import org.talend.sdk.component.api.meta.Documentation;
import org.talend.sdk.component.api.record.Record;
import org.talend.sdk.component.api.record.Schema;
import org.talend.sdk.component.api.service.record.RecordBuilderFactory;

/** Parquet Input (tFileInputParquet): reads the rows of a Parquet file. */
@Version(1)
@Icon(value = Icon.IconType.CUSTOM, custom = "parquet-input")
@Emitter(name = "InputParquet")
@Documentation("Reads the rows of an Apache Parquet file.")
public class ParquetInput implements Serializable {

    private static final long serialVersionUID = 1L;

    private final InputConfiguration configuration;
    private final RecordBuilderFactory records;
    private transient Reader reader;
    private transient Schema schema;
    private transient List<Reader.In> columns;

    public ParquetInput(@Option("configuration") InputConfiguration configuration, RecordBuilderFactory records) {
        this.configuration = configuration;
        this.records = records;
    }

    @PostConstruct
    public void open() throws IOException {
        reader = new Reader(configuration);
        columns = reader.columns();
        Schema.Builder b = records.newSchemaBuilder(Schema.Type.RECORD);
        for (Reader.In in : columns) {
            Column c = in.column();
            b.withEntry(records.newEntryBuilder().withName(c.getLabel()).withType(Types.of(c)).withNullable(true).build());
        }
        schema = b.build();
    }

    @Producer
    public Record next() throws IOException {
        Object[] values = reader.next();
        if (values == null) return null;
        Record.Builder r = records.newRecordBuilder(schema);
        for (int i = 0; i < values.length; i++) {
            Object v = values[i];
            if (v == null) continue;
            Schema.Entry e = schema.getEntries().get(i);
            switch (e.getType()) {
                case STRING -> r.withString(e, v.toString());
                case INT -> r.withInt(e, ((Number) v).intValue());
                case LONG -> r.withLong(e, (Long) v);
                case FLOAT -> r.withFloat(e, (Float) v);
                case DOUBLE -> r.withDouble(e, (Double) v);
                case BOOLEAN -> r.withBoolean(e, (Boolean) v);
                case DECIMAL -> r.withDecimal(e, (BigDecimal) v);
                case DATETIME -> r.withDateTime(e, ZonedDateTime.ofInstant(((Date) v).toInstant(), ZoneOffset.UTC));
                case BYTES -> r.withBytes(e, (byte[]) v);
                default -> throw new IllegalStateException("Parquet Input: column " + e.getName() + " of type " + e.getType());
            }
        }
        return r.build();
    }

    @PreDestroy
    public void close() throws IOException {
        if (reader != null) reader.close();
    }
}
