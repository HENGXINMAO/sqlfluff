CREATE VECTOR INDEX ProductEmbeddings ON Products (Embedding)
    OPTIONS (distance_type = 'COSINE', num_leaves = 500);
CREATE VECTOR INDEX IF NOT EXISTS MessageNeighbors ON Messages (VectorData)
    STORING (ChannelId, CreatedAt)
    WHERE VectorData IS NOT NULL
    OPTIONS (
        distance_type = 'EUCLIDEAN',
        tree_depth = 2,
        num_leaves = 1000
    );
CREATE VECTOR INDEX ByCategoryEmbedding ON Catalog (Features, CategoryId)
    WHERE Features IS NOT NULL OPTIONS (distance_type = 'DOT_PRODUCT', num_leaves = 100);
ALTER VECTOR INDEX MessageNeighbors ADD STORED COLUMN AuthorId;
ALTER VECTOR INDEX MessageNeighbors DROP STORED COLUMN ChannelId;
ALTER VECTOR INDEX MessageNeighbors SET OPTIONS (disable_search = true);
ALTER VECTOR INDEX MessageNeighbors REBUILD;
DROP VECTOR INDEX MessageNeighbors;
DROP VECTOR INDEX ProductEmbeddings;
