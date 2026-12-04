package org.talaxia.components.parquet;

import java.io.IOException;
import java.io.Serializable;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import javax.annotation.PostConstruct;
import javax.annotation.PreDestroy;
import org.talend.sdk.component.api.component.AfterVariables;
import org.talend.sdk.component.api.component.Icon;
import org.talend.sdk.component.api.component.Version;
import org.talend.sdk.component.api.configuration.Option;
import org.talend.sdk.component.api.meta.Documentation;
import org.talend.sdk.component.api.processor.ElementListener;
import org.talend.sdk.component.api.processor.Processor;
import org.talend.sdk.component.api.record.Record;

/**
 * Parquet Output (tFileOutputParquet): writes its input rows to a Parquet file, made when the component starts (with no
 * rows it holds the columns only). FILE_NAME is the file written.
 */
@Version(1)
@Icon(value = Icon.IconType.CUSTOM, custom = "parquet-output")
@Processor(name = "OutputParquet")
@AfterVariables.AfterVariable(value = "FILE_NAME", description = "The file written (its numbered name when the file was there already)", type = String.class)
@Documentation("Writes rows to an Apache Parquet file.")
public class ParquetOutput implements Serializable {

    private static final long serialVersionUID = 1L;

    private final OutputConfiguration configuration;
    private transient Writer writer;
    private transient List<Column> columns;

    public ParquetOutput(@Option("configuration") OutputConfiguration configuration) {
        this.configuration = configuration;
    }

    @PostConstruct
    public void init() throws IOException {
        columns = configuration.getSchema();
        writer = new Writer(configuration);
    }

    @ElementListener
    public void onNext(Record record) throws IOException {
        Object[] values = new Object[columns.size()];
        for (int i = 0; i < values.length; i++) {
            String name = columns.get(i).getLabel();
            values[i] = record.getSchema().getEntry(name) == null ? null : record.get(Object.class, name);
        }
        writer.write(values);
    }

    @PreDestroy
    public void close() throws IOException {
        if (writer != null) writer.close();
    }

    @AfterVariables.AfterVariableContainer
    public Map<String, Object> afterVariables() {
        Map<String, Object> out = new HashMap<>();
        if (writer != null) {
            out.put("FILE_NAME", writer.path().toString());
        }
        return out;
    }
}
