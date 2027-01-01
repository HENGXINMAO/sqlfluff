CREATE SEARCH INDEX ArticleSearch ON Articles (BodyTokens);
CREATE SEARCH INDEX ArticleByTenant ON Articles (TitleTokens, BodyTokens)
    STORING (AuthorId, PublishedAt)
    PARTITION BY TenantId, Locale
    ORDER BY PublishedAt DESC
    WHERE PublishedAt IS NOT NULL
    OPTIONS (sort_order_sharding = true);
CREATE SEARCH INDEX ArticlesByAuthor ON Articles (TitleTokens)
    PARTITION BY AuthorId, INTERLEAVE IN Authors;
CREATE SEARCH INDEX DocumentTags ON Documents (TagTokens)
    UNNEST (Tags) AS TagName
    PARTITION BY TagName;
CREATE SEARCH INDEX MessagesByRoom ON Messages (TextTokens)
    STORING (CreatedAt) PARTITION BY RoomId ORDER BY CreatedAt ASC
    WHERE RoomId IS NOT NULL AND CreatedAt IS NOT NULL;
ALTER SEARCH INDEX ArticleSearch ADD COLUMN TitleTokens;
ALTER SEARCH INDEX ArticleSearch DROP COLUMN TitleTokens;
ALTER SEARCH INDEX ArticleSearch ADD STORED COLUMN Locale;
ALTER SEARCH INDEX ArticleSearch DROP STORED COLUMN Locale;
DROP SEARCH INDEX ArticleSearch;
DROP SEARCH INDEX IF EXISTS ArticleByTenant;
