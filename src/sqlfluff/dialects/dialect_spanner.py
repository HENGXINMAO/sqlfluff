"""GoogleSQL for Cloud Spanner, using BigQuery's GoogleSQL query grammar.

See https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language
and https://cloud.google.com/spanner/docs/reference/standard-sql/dml-syntax.
"""

from sqlfluff.core.dialects import load_raw_dialect
from sqlfluff.core.parser import (
    AnyNumberOf,
    AnySetOf,
    BaseSegment,
    Bracketed,
    CodeSegment,
    Dedent,
    Delimited,
    Indent,
    Matchable,
    MultiStringParser,
    OneOf,
    Ref,
    Sequence,
    StringLexer,
    StringParser,
    SymbolSegment,
)
from sqlfluff.dialects import dialect_ansi as ansi
from sqlfluff.dialects import dialect_bigquery as bigquery
from sqlfluff.dialects.dialect_spanner_keywords import (
    spanner_reserved_keywords,
    spanner_unreserved_keywords,
)

bigquery_dialect = load_raw_dialect("bigquery")
spanner_dialect = bigquery_dialect.copy_as(
    "spanner",
    formatted_name="Cloud Spanner (GoogleSQL)",
    docstring="""The GoogleSQL interface to
`Cloud Spanner <https://cloud.google.com/spanner/docs/reference/standard-sql/overview>`_.
Use :code:`dialect = spanner` for GoogleSQL migrations and queries. Spanner's
PostgreSQL interface is outside the scope of this dialect.

**Quotes**: Identifiers use |back_quotes|. Strings can use single or double
quotes. Named parameters use :code:`@name` and hints use :code:`@{...}`.

The query grammar inherits from BigQuery. Spanner has its own reserved words,
data definition statements and DML extensions, including interleaved tables,
row deletion policies, change streams and :code:`THEN RETURN`.""",
)

# Keep the parent's grammar keywords available even when Spanner allows
# those words as unquoted identifiers (e.g. PRIMARY).
spanner_dialect.sets("unreserved_keywords").update(
    spanner_dialect.sets("reserved_keywords")
)
spanner_dialect.sets("reserved_keywords").clear()
spanner_dialect.update_keywords_set_from_multiline_string(
    "reserved_keywords", spanner_reserved_keywords
)
spanner_dialect.update_keywords_set_from_multiline_string(
    "unreserved_keywords", spanner_unreserved_keywords
)
spanner_dialect.sets("unreserved_keywords").difference_update(
    spanner_dialect.sets("reserved_keywords")
)

# Match a standalone @ only after BigQuery's @param and @@variable matchers.
spanner_dialect.insert_lexer_matchers(
    [StringLexer("at_sign", "@", CodeSegment)], before="word"
)
spanner_dialect.replace(
    FunctionContentsExpressionGrammar=bigquery_dialect.get_grammar(
        "FunctionContentsExpressionGrammar"
    ).copy(insert=[Sequence("SEQUENCE", Ref("SequenceReferenceSegment"))], at=0),
)
spanner_dialect.add(
    AtSignSegment=StringParser("@", SymbolSegment, type="at_sign"),
    AccessTargetGrammar=OneOf(
        Sequence("TABLE", "FUNCTION", Delimited(Ref("ObjectReferenceSegment"))),
        Sequence(OneOf("TABLE", "VIEW"), Delimited(Ref("TableReferenceSegment"))),
        Sequence("CHANGE", "STREAM", Delimited(Ref("ObjectReferenceSegment"))),
        Sequence("SEQUENCE", Delimited(Ref("SequenceReferenceSegment"))),
        Sequence("SCHEMA", OneOf("DEFAULT", Delimited(Ref("SchemaReferenceSegment")))),
        Sequence(
            "ALL",
            OneOf("TABLES", "SEQUENCES", "VIEWS", Sequence("CHANGE", "STREAMS")),
            "IN",
            "SCHEMA",
            Delimited(Ref("SchemaReferenceSegment")),
        ),
    ),
    RolePrivilegesGrammar=OneOf(
        Sequence("ROLE", Delimited(Ref("RoleReferenceSegment"))),
        Sequence(
            Delimited(
                Sequence(
                    OneOf("SELECT", "INSERT", "UPDATE", "DELETE", "EXECUTE", "USAGE"),
                    Ref("BracketedColumnReferenceListGrammar", optional=True),
                ),
            ),
            "ON",
            Ref("AccessTargetGrammar"),
        ),
    ),
    SequenceCounterGrammar=OneOf(
        Ref("NumericLiteralSegment"), Ref("QualifiedNumericLiteralSegment")
    ),
    SequenceOptionsGrammar=AnySetOf(
        "BIT_REVERSED_POSITIVE",
        Ref("SkipRangeSegment"),
        Sequence("START", "COUNTER", "WITH", Ref("SequenceCounterGrammar")),
        min_times=1,
    ),
    AlterSequenceOptionsGrammar=OneOf(
        Sequence("SET", Ref("OptionsSegment")),
        AnySetOf(
            Ref("SkipRangeSegment"),
            Sequence("NO", "SKIP", "RANGE"),
            Sequence("RESTART", "COUNTER", "WITH", Ref("SequenceCounterGrammar")),
            min_times=1,
        ),
    ),
    InterleaveOnDeleteGrammar=Sequence(
        "ON", "DELETE", OneOf("CASCADE", Sequence("NO", "ACTION"))
    ),
    TableStorageGrammar=AnyNumberOf(
        Sequence(
            Ref("CommaSegment"),
            OneOf(
                Ref("InterleaveClauseSegment"),
                Ref("RowDeletionPolicySegment"),
                Ref("OptionsSegment"),
            ),
        ),
        min_times=1,
    ),
    AlterStorageGrammar=OneOf(
        Sequence(
            "SET",
            OneOf(
                Ref("InterleaveOnDeleteGrammar"),
                Ref("InterleaveClauseSegment"),
                Ref("OptionsSegment"),
            ),
        ),
        Sequence(OneOf("ADD", "REPLACE"), Ref("RowDeletionPolicySegment")),
        Sequence("DROP", "ROW", "DELETION", "POLICY"),
    ),
    GeneratedColumnGrammar=OneOf(
        Sequence(
            "DEFAULT",
            Bracketed(Ref("ExpressionSegment")),
            Sequence(
                "ON", "UPDATE", Bracketed(Ref("ExpressionSegment")), optional=True
            ),
        ),
        Sequence(
            "AS",
            Bracketed(Ref("ExpressionSegment")),
            Ref.keyword("STORED", optional=True),
        ),
        Sequence(
            "GENERATED",
            "BY",
            "DEFAULT",
            "AS",
            "IDENTITY",
            Bracketed(Ref("SequenceOptionsGrammar"), optional=True),
        ),
        "AUTO_INCREMENT",
    ),
    StoringClauseGrammar=Sequence(
        "STORING", Ref("BracketedColumnReferenceListGrammar")
    ),
    DmlResultGrammar=Sequence(
        Sequence(
            "ASSERT_ROWS_MODIFIED",
            OneOf(Ref("NumericLiteralSegment"), Ref("ParameterizedSegment")),
            optional=True,
        ),
        Ref("ReturningClauseSegment", optional=True),
    ),
)


class HintSegment(BaseSegment):
    """An optimizer directive, distinct from a named query parameter.

    https://cloud.google.com/spanner/docs/reference/standard-sql/lexical#hints
    """

    type = "hint"
    match_grammar = Sequence(
        Ref("AtSignSegment"),
        Bracketed(
            Delimited(
                Sequence(
                    Delimited(Ref("ParameterNameSegment"), delimiter=Ref("DotSegment")),
                    Ref("EqualsSegment"),
                    OneOf(Ref("LiteralGrammar"), Ref("SingleIdentifierGrammar")),
                ),
            ),
            bracket_type="curly",
        ),
    )


class TableExpressionSegment(ansi.TableExpressionSegment):
    """Allow a table hint immediately after the referenced table, before its alias."""

    match_grammar = ansi.TableExpressionSegment.match_grammar.copy(
        insert=[Sequence(Ref("TableReferenceSegment"), Ref("HintSegment"))],
        before=Ref("TableReferenceSegment"),
    )


class DatatypeSegment(bigquery.DatatypeSegment):
    """Allow MAX lengths, fixed-length vectors and protocol buffer type paths.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-types
    """

    match_grammar = OneOf(
        Sequence(
            Ref("ArrayTypeSegment"),
            Bracketed(
                "VECTOR_LENGTH",
                Ref("RightArrowSegment"),
                Ref("NumericLiteralSegment"),
                optional=True,
            ),
        ),
        Ref("StructTypeSegment"),
        Sequence(
            OneOf(
                Ref("DatatypeIdentifierSegment"),
                MultiStringParser(
                    ["FLOAT32", "TOKENLIST", "UUID"],
                    CodeSegment,
                    type="data_type_identifier",
                ),
            ),
            OneOf(Bracketed("MAX"), Ref("BracketedArguments"), optional=True),
        ),
        Ref("ObjectReferenceSegment"),
    )


class SkipRangeSegment(BaseSegment):
    """The comma between sequence bounds is not a column separator."""

    type = "skip_range"
    match_grammar = Sequence(
        "SKIP",
        "RANGE",
        Ref("SequenceCounterGrammar"),
        Ref("CommaSegment"),
        Ref("SequenceCounterGrammar"),
    )


class CreateSequenceStatementSegment(ansi.CreateSequenceStatementSegment):
    """Spanner sequence options can be specified as clauses or via OPTIONS."""

    match_grammar = Sequence(
        "CREATE",
        "SEQUENCE",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("SequenceReferenceSegment"),
        Ref("SequenceOptionsGrammar", optional=True),
        Ref("OptionsSegment", optional=True),
    )


class DropSequenceStatementSegment(ansi.DropSequenceStatementSegment):
    """Spanner allows IF EXISTS when dropping a sequence."""

    match_grammar = Sequence(
        "DROP",
        "SEQUENCE",
        Ref("IfExistsGrammar", optional=True),
        Ref("SequenceReferenceSegment"),
    )


class AlterSequenceStatementSegment(ansi.AlterSequenceStatementSegment):
    """Change a sequence's counter, skipped range or options."""

    match_grammar = Sequence(
        "ALTER",
        "SEQUENCE",
        Ref("SequenceReferenceSegment"),
        Ref("AlterSequenceOptionsGrammar"),
    )


class ColumnDefinitionSegment(bigquery.ColumnDefinitionSegment):
    """Spanner column definition, including generated and identity columns."""

    match_grammar = Sequence(
        Ref("SingleIdentifierGrammar"),
        Ref("DatatypeSegment"),
        Sequence("NOT", "NULL", optional=True),
        Ref("GeneratedColumnGrammar", optional=True),
        Ref.keyword("HIDDEN", optional=True),
        Sequence(OneOf("PRIMARY", "PLACEMENT"), "KEY", optional=True),
        Ref("OptionsSegment", optional=True),
    )


class TableConstraintSegment(ansi.TableConstraintSegment):
    """Named or unnamed CHECK and FOREIGN KEY constraints."""

    match_grammar = Sequence(
        Sequence("CONSTRAINT", Ref("SingleIdentifierGrammar"), optional=True),
        OneOf(
            Sequence("CHECK", Bracketed(Ref("ExpressionSegment"))),
            Sequence(
                "FOREIGN",
                "KEY",
                Ref("BracketedColumnReferenceListGrammar"),
                "REFERENCES",
                Ref("TableReferenceSegment"),
                Ref("BracketedColumnReferenceListGrammar"),
                Sequence(
                    "ON",
                    "DELETE",
                    OneOf("CASCADE", Sequence("NO", "ACTION"), Sequence("SET", "NULL")),
                    optional=True,
                ),
                Sequence(Ref.keyword("NOT", optional=True), "ENFORCED", optional=True),
            ),
        ),
    )


class InterleaveClauseSegment(BaseSegment):
    """The table or index shares a key prefix with another table."""

    type = "interleave_clause"
    match_grammar = Sequence(
        "INTERLEAVE",
        "IN",
        Ref.keyword("PARENT", optional=True),
        Ref("TableReferenceSegment"),
        Ref("InterleaveOnDeleteGrammar", optional=True),
    )


class RowDeletionPolicySegment(BaseSegment):
    """A time-to-live policy for table rows."""

    type = "row_deletion_policy"
    match_grammar = Sequence(
        "ROW",
        "DELETION",
        "POLICY",
        Bracketed(
            "OLDER_THAN",
            Bracketed(
                Ref("ColumnReferenceSegment"),
                Ref("CommaSegment"),
                "INTERVAL",
                Ref("NumericLiteralSegment"),
                "DAY",
            ),
        ),
    )


class CreateTableStatementSegment(bigquery.CreateTableStatementSegment):
    """Spanner allows a primary key outside the column list, including an empty key.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_table
    """

    match_grammar = Sequence(
        "CREATE",
        "TABLE",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("TableReferenceSegment"),
        Bracketed(
            Delimited(
                Ref("TableConstraintSegment"),
                Sequence("SYNONYM", Bracketed(Ref("SingleIdentifierGrammar"))),
                Ref("ColumnDefinitionSegment"),
                allow_trailing=True,
                optional=True,
            ),
        ),
        Sequence(
            "PRIMARY",
            "KEY",
            Bracketed(Delimited(Ref("IndexColumnDefinitionSegment"), optional=True)),
            optional=True,
        ),
        Ref("TableStorageGrammar", optional=True),
    )


class AlterTableStatementSegment(bigquery.AlterTableStatementSegment):
    """Spanner table changes, including column backfills and interleaving.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#alter_table
    """

    _column_change = OneOf(
        Sequence(
            Ref("DatatypeSegment", exclude=OneOf("SET", "DROP", "ALTER")),
            Sequence("NOT", "NULL", optional=True),
            Ref("GeneratedColumnGrammar", optional=True),
        ),
        Sequence(
            "SET",
            OneOf(
                Ref("OptionsSegment"),
                Sequence(
                    OneOf("DEFAULT", Sequence("ON", "UPDATE")),
                    Bracketed(Ref("ExpressionSegment")),
                ),
            ),
        ),
        Sequence("DROP", OneOf("DEFAULT", Sequence("ON", "UPDATE"))),
        Sequence(
            "ALTER",
            "IDENTITY",
            OneOf(
                Sequence(
                    "SET",
                    OneOf(Ref("SkipRangeSegment"), Sequence("NO", "SKIP", "RANGE")),
                ),
                Sequence("RESTART", "COUNTER", "WITH", Ref("SequenceCounterGrammar")),
            ),
        ),
    )
    match_grammar = Sequence(
        "ALTER",
        "TABLE",
        Ref("IfExistsGrammar", optional=True),
        Ref("TableReferenceSegment"),
        OneOf(
            Sequence(OneOf("ADD", "DROP"), "SYNONYM", Ref("SingleIdentifierGrammar")),
            Sequence(
                "RENAME",
                "TO",
                Ref("TableReferenceSegment"),
                Sequence(
                    Ref("CommaSegment"),
                    "ADD",
                    "SYNONYM",
                    Ref("SingleIdentifierGrammar"),
                    optional=True,
                ),
            ),
            Ref("AlterStorageGrammar"),
            Sequence("ADD", Ref("TableConstraintSegment")),
            Sequence("DROP", "CONSTRAINT", Ref("SingleIdentifierGrammar")),
            Sequence(
                "ADD",
                Ref.keyword("COLUMN", optional=True),
                Ref("IfNotExistsGrammar", optional=True),
                Ref("ColumnDefinitionSegment"),
            ),
            Sequence(
                "DROP",
                Ref.keyword("COLUMN", optional=True),
                Ref("SingleIdentifierGrammar"),
            ),
            Sequence(
                "ALTER",
                Ref.keyword("COLUMN", optional=True),
                Ref("SingleIdentifierGrammar"),
                _column_change,
            ),
        ),
    )


class CreateQueueStatementSegment(BaseSegment):
    """Spanner queues share column definitions and storage clauses with tables.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_queue
    """

    type = "create_queue_statement"
    match_grammar = Sequence(
        "CREATE",
        "QUEUE",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("TableReferenceSegment"),
        Bracketed(Delimited(Ref("ColumnDefinitionSegment"))),
        "PRIMARY",
        "KEY",
        Bracketed(Delimited(Ref("IndexColumnDefinitionSegment"))),
        Ref("TableStorageGrammar", optional=True),
    )


class AlterQueueStatementSegment(BaseSegment):
    """Change a queue's options, interleaving or row deletion policy."""

    type = "alter_queue_statement"
    match_grammar = Sequence(
        "ALTER", "QUEUE", Ref("TableReferenceSegment"), Ref("AlterStorageGrammar")
    )


class DropQueueStatementSegment(BaseSegment):
    """Drop a queue."""

    type = "drop_queue_statement"
    match_grammar = Sequence(
        "DROP",
        "QUEUE",
        Ref("IfExistsGrammar", optional=True),
        Ref("TableReferenceSegment"),
    )


class GraphPropertiesSegment(BaseSegment):
    """All, none or a list of derived properties on a graph element."""

    type = "graph_properties"
    match_grammar = OneOf(
        Sequence("NO", "PROPERTIES"),
        Sequence(
            "PROPERTIES",
            OneOf(
                Sequence(
                    Ref.keyword("ARE", optional=True),
                    "ALL",
                    "COLUMNS",
                    Sequence(
                        "EXCEPT",
                        Ref("BracketedColumnReferenceListGrammar"),
                        optional=True,
                    ),
                ),
                Bracketed(
                    Delimited(
                        Sequence(
                            Ref("ExpressionSegment"),
                            Ref("AsAliasExpressionSegment", optional=True),
                            Ref("OptionsSegment", optional=True),
                        ),
                    ),
                ),
            ),
        ),
    )


class GraphLabelSegment(BaseSegment):
    """A graph element can have multiple labels with distinct properties."""

    type = "graph_label"
    match_grammar = Sequence(
        OneOf(
            Sequence("LABEL", Ref("SingleIdentifierGrammar")),
            Sequence("DEFAULT", "LABEL", Ref("OptionsSegment", optional=True)),
        ),
        Ref("GraphPropertiesSegment", optional=True),
    )


class CreatePropertyGraphStatementSegment(BaseSegment):
    """Map tables to nodes and edges in a Spanner property graph.

    https://cloud.google.com/spanner/docs/reference/standard-sql/graph-schema-statements
    """

    type = "create_property_graph_statement"
    _element = Sequence(
        Ref("TableReferenceSegment"),
        Ref("AsAliasExpressionSegment", optional=True),
        Sequence("KEY", Ref("BracketedColumnReferenceListGrammar"), optional=True),
    )
    _endpoint = Sequence(
        "KEY",
        Ref("BracketedColumnReferenceListGrammar"),
        "REFERENCES",
        Ref("SingleIdentifierGrammar"),
        Ref("BracketedColumnReferenceListGrammar", optional=True),
    )
    _properties = Sequence(
        OneOf(
            AnyNumberOf(Ref("GraphLabelSegment"), min_times=1),
            Ref("GraphPropertiesSegment"),
            optional=True,
        ),
        Sequence(
            "DYNAMIC", "LABEL", Bracketed(Ref("ColumnReferenceSegment")), optional=True
        ),
        Sequence(
            "DYNAMIC",
            "PROPERTIES",
            Bracketed(Ref("ColumnReferenceSegment")),
            optional=True,
        ),
        optional=True,
    )
    match_grammar = Sequence(
        "CREATE",
        Ref("OrReplaceGrammar", optional=True),
        "PROPERTY",
        "GRAPH",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
        "NODE",
        "TABLES",
        Bracketed(Delimited(Sequence(_element, _properties))),
        Sequence(
            "EDGE",
            "TABLES",
            Bracketed(
                Delimited(
                    Sequence(
                        _element,
                        "SOURCE",
                        _endpoint,
                        "DESTINATION",
                        _endpoint,
                        _properties,
                    ),
                ),
            ),
            optional=True,
        ),
        Ref("OptionsSegment", optional=True),
    )


class DropPropertyGraphStatementSegment(BaseSegment):
    """Drop a property graph, preserving the underlying tables."""

    type = "drop_property_graph_statement"
    match_grammar = Sequence(
        "DROP",
        "PROPERTY",
        "GRAPH",
        Ref("IfExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
    )


class RenameTableStatementSegment(BaseSegment):
    """Rename one or more tables together."""

    type = "rename_table_statement"
    match_grammar = Sequence(
        "RENAME",
        "TABLE",
        Delimited(
            Sequence(Ref("TableReferenceSegment"), "TO", Ref("TableReferenceSegment"))
        ),
    )


class IndexColumnDefinitionSegment(ansi.IndexColumnDefinitionSegment):
    """A key part can be a column or a parenthesized expression."""

    match_grammar = Sequence(
        OneOf(Ref("SingleIdentifierGrammar"), Bracketed(Ref("ExpressionSegment"))),
        OneOf("ASC", "DESC", optional=True),
    )


class CreateIndexStatementSegment(ansi.CreateIndexStatementSegment):
    """Secondary indexes can filter NULLs, store extra columns and interleave.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_index
    """

    match_grammar = Sequence(
        "CREATE",
        Ref.keyword("UNIQUE", optional=True),
        Ref.keyword("NULL_FILTERED", optional=True),
        "INDEX",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("IndexReferenceSegment"),
        "ON",
        Ref("TableReferenceSegment"),
        Bracketed(Delimited(Ref("IndexColumnDefinitionSegment"))),
        Ref("StoringClauseGrammar", optional=True),
        Ref("IndexFilterSegment", optional=True),
        Sequence(Ref("CommaSegment"), Ref("InterleaveClauseSegment"), optional=True),
        Ref("OptionsSegment", optional=True),
    )


class IndexFilterSegment(BaseSegment):
    """Partial indexes exclude rows with null keys."""

    type = "where_clause"
    match_grammar = Sequence(
        "WHERE",
        Indent,
        Delimited(
            Sequence(Ref("ColumnReferenceSegment"), "IS", "NOT", "NULL"),
            delimiter=Ref.keyword("AND"),
        ),
        Dedent,
    )


class AlterIndexStatementSegment(BaseSegment):
    """Change the columns stored in a secondary index."""

    type = "alter_index_statement"
    match_grammar = Sequence(
        "ALTER",
        "INDEX",
        Ref("IndexReferenceSegment"),
        OneOf("ADD", "DROP"),
        "STORED",
        "COLUMN",
        Ref("ColumnReferenceSegment"),
        Ref("OptionsSegment", optional=True),
    )


class CreateSearchIndexStatementSegment(bigquery.CreateSearchIndexStatementSegment):
    """Full-text indexes can combine token lists, partitioning and sorting.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_search_index
    """

    match_grammar = Sequence(
        "CREATE",
        "SEARCH",
        "INDEX",
        Ref("IndexReferenceSegment"),
        "ON",
        Ref("TableReferenceSegment"),
        Ref("BracketedColumnReferenceListGrammar"),
        Delimited(
            Sequence(
                "UNNEST",
                Bracketed(Ref("ColumnReferenceSegment")),
                "AS",
                Ref("SingleIdentifierGrammar"),
            ),
            optional=True,
        ),
        Ref("StoringClauseGrammar", optional=True),
        Sequence(
            "PARTITION",
            "BY",
            Delimited(
                Ref("ColumnReferenceSegment", exclude=Sequence("INTERLEAVE", "IN"))
            ),
            optional=True,
        ),
        Sequence("ORDER", "BY", Ref("IndexColumnDefinitionSegment"), optional=True),
        Ref("IndexFilterSegment", optional=True),
        Sequence(Ref("CommaSegment"), Ref("InterleaveClauseSegment"), optional=True),
        Ref("OptionsSegment", optional=True),
    )


class AlterSearchIndexStatementSegment(BaseSegment):
    """Add or remove a token or stored column from a search index."""

    type = "alter_search_index_statement"
    match_grammar = Sequence(
        "ALTER",
        "SEARCH",
        "INDEX",
        Ref("IndexReferenceSegment"),
        OneOf("ADD", "DROP"),
        Ref.keyword("STORED", optional=True),
        "COLUMN",
        Ref("ColumnReferenceSegment"),
    )


class DropSearchIndexStatementSegment(bigquery.DropSearchIndexStatementSegment):
    """Spanner identifies the index without an ON clause."""

    match_grammar = Sequence(
        "DROP",
        "SEARCH",
        "INDEX",
        Ref("IfExistsGrammar", optional=True),
        Ref("IndexReferenceSegment"),
    )


class CreateVectorIndexStatementSegment(bigquery.CreateVectorIndexStatementSegment):
    """Index an embedding with optional extra key columns and stored values.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_vector_index
    """

    match_grammar = Sequence(
        "CREATE",
        "VECTOR",
        "INDEX",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("IndexReferenceSegment"),
        "ON",
        Ref("TableReferenceSegment"),
        Ref("BracketedColumnReferenceListGrammar"),
        Ref("StoringClauseGrammar", optional=True),
        Ref("IndexFilterSegment", optional=True),
        Ref("OptionsSegment"),
    )


class AlterVectorIndexStatementSegment(BaseSegment):
    """Rebuild a vector index, modify stored columns or change availability."""

    type = "alter_vector_index_statement"
    match_grammar = Sequence(
        "ALTER",
        "VECTOR",
        "INDEX",
        Ref("IndexReferenceSegment"),
        OneOf(
            Sequence(
                OneOf("ADD", "DROP"), "STORED", "COLUMN", Ref("ColumnReferenceSegment")
            ),
            Sequence("SET", Ref("OptionsSegment")),
            "REBUILD",
        ),
    )


class DropVectorIndexStatementSegment(bigquery.DropVectorIndexStatementSegment):
    """Spanner identifies the vector index without an ON clause."""

    match_grammar = Sequence(
        "DROP",
        "VECTOR",
        "INDEX",
        Ref("IfExistsGrammar", optional=True),
        Ref("IndexReferenceSegment"),
    )


class ChangeStreamForClauseSegment(BaseSegment):
    """Track all tables, entire tables, specific columns or just primary keys."""

    type = "change_stream_for_clause"
    match_grammar = Sequence(
        "FOR",
        OneOf(
            "ALL",
            Delimited(
                Sequence(
                    Ref("TableReferenceSegment"),
                    Bracketed(
                        Delimited(Ref("ColumnReferenceSegment"), optional=True),
                        optional=True,
                    ),
                )
            ),
        ),
    )


class CreateChangeStreamStatementSegment(BaseSegment):
    """Define a change stream with an optional initial watch list.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_change_stream
    """

    type = "create_change_stream_statement"
    match_grammar = Sequence(
        "CREATE",
        "CHANGE",
        "STREAM",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
        Ref("ChangeStreamForClauseSegment", optional=True),
        Ref("OptionsSegment", optional=True),
    )


class AlterChangeStreamStatementSegment(BaseSegment):
    """Replace the watch list, stop tracking all tables or set stream options."""

    type = "alter_change_stream_statement"
    match_grammar = Sequence(
        "ALTER",
        "CHANGE",
        "STREAM",
        Ref("ObjectReferenceSegment"),
        OneOf(
            Sequence(
                "SET", OneOf(Ref("ChangeStreamForClauseSegment"), Ref("OptionsSegment"))
            ),
            Sequence("DROP", "FOR", "ALL"),
        ),
    )


class DropChangeStreamStatementSegment(BaseSegment):
    """Drop a change stream."""

    type = "drop_change_stream_statement"
    match_grammar = Sequence(
        "DROP",
        "CHANGE",
        "STREAM",
        Ref("IfExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
    )


class AlterDatabaseStatementSegment(BaseSegment):
    """Set default database options."""

    type = "alter_database_statement"
    match_grammar = Sequence(
        "ALTER",
        "DATABASE",
        Ref("DatabaseReferenceSegment"),
        "SET",
        Ref("OptionsSegment"),
    )


class CreateLocalityGroupStatementSegment(BaseSegment):
    """Create a storage policy for tables, columns and indexes."""

    type = "create_locality_group_statement"
    match_grammar = Sequence(
        "CREATE",
        "LOCALITY",
        "GROUP",
        Ref("SingleIdentifierGrammar"),
        Ref("OptionsSegment", optional=True),
    )


class AlterLocalityGroupStatementSegment(BaseSegment):
    """Update storage options on a locality group."""

    type = "alter_locality_group_statement"
    match_grammar = Sequence(
        "ALTER",
        "LOCALITY",
        "GROUP",
        Ref("SingleIdentifierGrammar"),
        "SET",
        Ref("OptionsSegment"),
    )


class DropLocalityGroupStatementSegment(BaseSegment):
    """Drop a named locality group."""

    type = "drop_locality_group_statement"
    match_grammar = Sequence(
        "DROP", "LOCALITY", "GROUP", Ref("SingleIdentifierGrammar")
    )


class CreatePlacementStatementSegment(BaseSegment):
    """Associate a placement key with an instance partition."""

    type = "create_placement_statement"
    match_grammar = Sequence(
        "CREATE",
        "PLACEMENT",
        Ref("SingleIdentifierGrammar"),
        Ref("OptionsSegment", optional=True),
    )


class DropPlacementStatementSegment(BaseSegment):
    """Drop an instance partition mapping."""

    type = "drop_placement_statement"
    match_grammar = Sequence("DROP", "PLACEMENT", Ref("SingleIdentifierGrammar"))


class CreateProtoBundleStatementSegment(BaseSegment):
    """Register protocol buffer types as a bundle."""

    type = "create_proto_bundle_statement"
    match_grammar = Sequence(
        "CREATE", "PROTO", "BUNDLE", Bracketed(Delimited(Ref("ObjectReferenceSegment")))
    )


class AlterProtoBundleStatementSegment(BaseSegment):
    """A single statement can add, update and remove types."""

    type = "alter_proto_bundle_statement"
    match_grammar = Sequence(
        "ALTER",
        "PROTO",
        "BUNDLE",
        AnySetOf(
            Sequence("INSERT", Bracketed(Delimited(Ref("ObjectReferenceSegment")))),
            Sequence("UPDATE", Bracketed(Delimited(Ref("ObjectReferenceSegment")))),
            Sequence("DELETE", Bracketed(Delimited(Ref("ObjectReferenceSegment")))),
            min_times=1,
        ),
    )


class DropProtoBundleStatementSegment(BaseSegment):
    """Remove the database's protocol buffer bundle."""

    type = "drop_proto_bundle_statement"
    match_grammar = Sequence("DROP", "PROTO", "BUNDLE")


class CreateViewStatementSegment(bigquery.CreateViewStatementSegment):
    """Spanner view definitions specify whose privileges to use."""

    match_grammar = Sequence(
        "CREATE",
        Ref("OrReplaceGrammar", optional=True),
        "VIEW",
        Ref("TableReferenceSegment"),
        "SQL",
        "SECURITY",
        OneOf("INVOKER", "DEFINER"),
        "AS",
        Ref("SelectableGrammar"),
    )


class CreateModelStatementSegment(ansi.CreateModelStatementSegment):
    """A remote prediction model with explicit or inferred input and output.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_model
    """

    _columns = Bracketed(Delimited(Ref("ColumnDefinitionSegment")))
    match_grammar = Sequence(
        "CREATE",
        Ref("OrReplaceGrammar", optional=True),
        "MODEL",
        Ref("IfNotExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
        Sequence("INPUT", _columns, "OUTPUT", _columns, optional=True),
        "REMOTE",
        Ref("OptionsSegment", optional=True),
    )


class AlterModelStatementSegment(BaseSegment):
    """Change a model's remote endpoint or batch options."""

    type = "alter_model_statement"
    match_grammar = Sequence(
        "ALTER",
        "MODEL",
        Ref("IfExistsGrammar", optional=True),
        Ref("ObjectReferenceSegment"),
        "SET",
        Ref("OptionsSegment"),
    )


class AlterStatisticsStatementSegment(BaseSegment):
    """Set garbage collection options on a statistics package."""

    type = "alter_statistics_statement"
    match_grammar = Sequence(
        "ALTER",
        "STATISTICS",
        Ref("SingleIdentifierGrammar"),
        "SET",
        Ref("OptionsSegment"),
    )


class CreateFunctionStatementSegment(bigquery.CreateFunctionStatementSegment):
    """Spanner supports default arguments and both SQL and remote functions.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#create_function
    """

    match_grammar = Sequence(
        "CREATE",
        Ref("OrReplaceGrammar", optional=True),
        "FUNCTION",
        Ref("FunctionNameSegment"),
        Bracketed(
            Delimited(
                Sequence(
                    Ref("ParameterNameSegment"),
                    Ref("DatatypeSegment"),
                    Sequence("DEFAULT", Ref("ExpressionSegment"), optional=True),
                ),
                optional=True,
            )
        ),
        Sequence("RETURNS", Ref("DatatypeSegment"), optional=True),
        OneOf("VOLATILE", Sequence("NOT", "DETERMINISTIC"), optional=True),
        Sequence("SQL", "SECURITY", "INVOKER", optional=True),
        OneOf(
            Sequence("LANGUAGE", Ref("SingleIdentifierGrammar")),
            "REMOTE",
            optional=True,
        ),
        Sequence("AS", Bracketed(Ref("ExpressionSegment")), optional=True),
        Ref("OptionsSegment", optional=True),
    )


class GrantStatementSegment(bigquery.GrantStatementSegment):
    """Grant access or role membership to one or more database roles.

    https://cloud.google.com/spanner/docs/reference/standard-sql/data-definition-language#grant
    """

    match_grammar = Sequence(
        "GRANT",
        Ref("RolePrivilegesGrammar"),
        "TO",
        "ROLE",
        Delimited(Ref("RoleReferenceSegment")),
    )


class RevokeStatementSegment(bigquery.RevokeStatementSegment):
    """Revoke privileges from database roles rather than BigQuery IAM principals."""

    match_grammar = Sequence(
        "REVOKE",
        Ref("RolePrivilegesGrammar"),
        "FROM",
        "ROLE",
        Delimited(Ref("RoleReferenceSegment")),
    )


class ReturningClauseSegment(BaseSegment):
    """Spanner DML can return expressions and the action taken per row.

    https://cloud.google.com/spanner/docs/reference/standard-sql/dml-syntax#then_return
    """

    type = "returning_clause"
    match_grammar = Sequence(
        "THEN",
        "RETURN",
        Sequence(
            "WITH",
            "ACTION",
            Ref("AsAliasExpressionSegment", optional=True),
            optional=True,
        ),
        Indent,
        Delimited(Ref("SelectClauseElementSegment")),
        Dedent,
    )


class OnConflictClauseSegment(BaseSegment):
    """Insert conflict handling, using a column list or a unique constraint."""

    type = "on_conflict_clause"
    match_grammar = Sequence(
        "ON",
        "CONFLICT",
        OneOf(
            Ref("BracketedColumnReferenceListGrammar"),
            Sequence("ON", "UNIQUE", "CONSTRAINT", Ref("IndexReferenceSegment")),
            optional=True,
        ),
        "DO",
        OneOf(
            "NOTHING",
            Sequence(
                "UPDATE",
                Ref("SetClauseListSegment"),
                Ref("WhereClauseSegment", optional=True),
            ),
        ),
    )


class InsertStatementSegment(bigquery.InsertStatementSegment):
    """Add insert modes and conflict handling while keeping SELECT and VALUES.

    https://cloud.google.com/spanner/docs/reference/standard-sql/dml-syntax#insert-statement
    """

    match_grammar = Sequence(
        "INSERT",
        Sequence("OR", OneOf("IGNORE", "UPDATE"), optional=True),
        Ref.keyword("INTO", optional=True),
        Indent,
        Ref("TableReferenceSegment"),
        Ref("AsAliasExpressionSegment", optional=True),
        Ref("BracketedColumnReferenceListGrammar", optional=True),
        Dedent,
        Ref(
            "SelectableGrammar",
            terminators=[
                Sequence("ON", "CONFLICT"),
                "ASSERT_ROWS_MODIFIED",
                Sequence("THEN", "RETURN"),
            ],
        ),
        Ref(
            "OnConflictClauseSegment",
            optional=True,
            terminators=["ASSERT_ROWS_MODIFIED", Sequence("THEN", "RETURN")],
        ),
        Ref("DmlResultGrammar", optional=True),
    )


class UpdateStatementSegment(ansi.UpdateStatementSegment):
    """Update rows with a table hint and optionally return the new values."""

    match_grammar = Sequence(
        "UPDATE",
        Indent,
        Ref("TableReferenceSegment"),
        Ref("HintSegment", optional=True),
        Ref("AliasExpressionSegment", exclude=Ref.keyword("SET"), optional=True),
        Dedent,
        Ref("SetClauseListSegment"),
        Ref("WhereClauseSegment", terminators=[Sequence("THEN", "RETURN")]),
        Ref("ReturningClauseSegment", optional=True),
    )


class DeleteStatementSegment(bigquery.DeleteStatementSegment):
    """Delete rows with a table hint and optionally return the old values."""

    match_grammar = Sequence(
        "DELETE",
        Ref.keyword("FROM", optional=True),
        Indent,
        Ref("TableReferenceSegment"),
        Ref("HintSegment", optional=True),
        Ref("AliasExpressionSegment", optional=True),
        Dedent,
        Ref("WhereClauseSegment", terminators=[Sequence("THEN", "RETURN")]),
        Ref("ReturningClauseSegment", optional=True),
    )


class StatementSegment(bigquery.StatementSegment):
    """Accept statement-level hints and Spanner-specific DDL."""

    match_grammar: Matchable = Sequence(
        Ref("HintSegment", optional=True),
        bigquery.StatementSegment.match_grammar.copy(
            insert=[
                Ref("CreateQueueStatementSegment"),
                Ref("AlterQueueStatementSegment"),
                Ref("DropQueueStatementSegment"),
                Ref("CreatePropertyGraphStatementSegment"),
                Ref("DropPropertyGraphStatementSegment"),
                Ref("AlterDatabaseStatementSegment"),
                Ref("AlterVectorIndexStatementSegment"),
                Ref("AlterStatisticsStatementSegment"),
                Ref("RenameTableStatementSegment"),
                Ref("AlterIndexStatementSegment"),
                Ref("AlterSearchIndexStatementSegment"),
                Ref("CreateChangeStreamStatementSegment"),
                Ref("AlterChangeStreamStatementSegment"),
                Ref("DropChangeStreamStatementSegment"),
                Ref("CreateLocalityGroupStatementSegment"),
                Ref("AlterLocalityGroupStatementSegment"),
                Ref("DropLocalityGroupStatementSegment"),
                Ref("CreatePlacementStatementSegment"),
                Ref("DropPlacementStatementSegment"),
                Ref("CreateProtoBundleStatementSegment"),
                Ref("AlterProtoBundleStatementSegment"),
                Ref("DropProtoBundleStatementSegment"),
                Ref("AlterModelStatementSegment"),
            ]
        ),
    )
