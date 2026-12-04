package org.talaxia.components.parquet;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;
import org.talend.sdk.component.api.configuration.Option;
import org.talend.sdk.component.api.configuration.constraint.Required;
import org.talend.sdk.component.api.configuration.ui.DefaultValue;
import org.talend.sdk.component.api.configuration.ui.layout.GridLayout;
import org.talend.sdk.component.api.configuration.ui.widget.Structure;
import org.talend.sdk.component.api.meta.Documentation;

/** Parquet Input's settings. */
@GridLayout(names = GridLayout.FormType.MAIN, value = {@GridLayout.Row("file"), @GridLayout.Row("missingColumns"), @GridLayout.Row("schema")})
@GridLayout(names = GridLayout.FormType.ADVANCED, value = {@GridLayout.Row("nestedColumns")})
public class InputConfiguration implements Serializable {

    private static final long serialVersionUID = 1L;

    @Option
    @Required
    @Documentation("The Parquet file to read.")
    private String file;

    @Option
    @DefaultValue("ERROR")
    @Documentation("What to do with a schema column the file does not have: stop, or give it an empty value.")
    private MissingColumns missingColumns = MissingColumns.ERROR;

    @Option
    @DefaultValue("ERROR")
    @Documentation("What to do with a nested column (a list, a map or a structure): stop, or read it as JSON text into a String column.")
    private NestedColumns nestedColumns = NestedColumns.ERROR;

    @Option
    @Structure(type = Structure.Type.OUT)
    @Documentation("The schema: the columns to read, by name.")
    private List<Column> schema = new ArrayList<>();

    public String getFile() {
        return file;
    }

    public void setFile(String file) {
        this.file = file;
    }

    public MissingColumns getMissingColumns() {
        return missingColumns;
    }

    public void setMissingColumns(MissingColumns missingColumns) {
        this.missingColumns = missingColumns;
    }

    public NestedColumns getNestedColumns() {
        return nestedColumns;
    }

    public void setNestedColumns(NestedColumns nestedColumns) {
        this.nestedColumns = nestedColumns;
    }

    public List<Column> getSchema() {
        return schema;
    }

    public void setSchema(List<Column> schema) {
        this.schema = schema;
    }
}
