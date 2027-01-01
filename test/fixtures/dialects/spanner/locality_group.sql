CREATE LOCALITY GROUP latency_sensitive OPTIONS (storage = 'ssd');
CREATE LOCALITY GROUP historical OPTIONS (
    storage = 'ssd',
    ssd_to_hdd_spill_timespan = '30d'
);
ALTER LOCALITY GROUP historical SET OPTIONS (storage = 'hdd');
DROP LOCALITY GROUP historical;
CREATE PLACEMENT east_data OPTIONS (instance_partition = 'east');
CREATE PLACEMENT west_data OPTIONS (
    instance_partition = 'west', default_leader = 'us-west1'
);
DROP PLACEMENT east_data;
