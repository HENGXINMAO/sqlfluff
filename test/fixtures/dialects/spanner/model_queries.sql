SELECT PaymentId, Score
FROM ML.PREDICT(MODEL RiskScores, TABLE Payments)
WHERE Score > @threshold;

INSERT INTO ProductVectors (ProductId, Embedding)
SELECT ProductId, VectorData
FROM ML.PREDICT(
    MODEL Embeddings,
    (SELECT ProductId, Description AS Content FROM Products WHERE Active)
);

SELECT p.ProductId, p.DisplayName
FROM Products@{FORCE_INDEX=ProductEmbeddings} AS p
WHERE p.Embedding IS NOT NULL
ORDER BY APPROX_COSINE_DISTANCE(
    @query_vector, p.Embedding, options => JSON '{"num_leaves_to_search": 20}'
)
LIMIT 10;
