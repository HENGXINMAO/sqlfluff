CREATE MODEL RiskScores
    INPUT (Amount FLOAT64, Merchant STRING(MAX) OPTIONS (required = false))
    OUTPUT (Score FLOAT64)
    REMOTE OPTIONS (
        endpoint = '//aiplatform.googleapis.com/projects/shop/locations/us-central1/endpoints/123',
        default_batch_size = 16
    );
CREATE OR REPLACE MODEL Embeddings
    INPUT (Content STRING(MAX))
    OUTPUT (VectorData ARRAY<FLOAT32>)
    REMOTE OPTIONS (
        endpoints = [
            '//aiplatform.googleapis.com/projects/search/locations/us-central1/endpoints/101',
            '//aiplatform.googleapis.com/projects/search/locations/us-east1/endpoints/102'
        ]
    );
CREATE MODEL IF NOT EXISTS QualityCheck REMOTE
    OPTIONS (endpoint = '//aiplatform.googleapis.com/projects/sample/locations/us-east1/endpoints/100');
ALTER MODEL RiskScores SET OPTIONS (default_batch_size = 32);
ALTER MODEL IF EXISTS QualityCheck SET OPTIONS (
    endpoint = '//aiplatform.googleapis.com/projects/sample/locations/us-east1/endpoints/200'
);
DROP MODEL IF EXISTS Embeddings;
DROP MODEL RiskScores;
