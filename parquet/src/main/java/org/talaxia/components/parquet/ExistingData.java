package org.talaxia.components.parquet;

/** What a partitioned write does with files already in its folder. */
public enum ExistingData {
    ADD, REPLACE, ERROR
}
