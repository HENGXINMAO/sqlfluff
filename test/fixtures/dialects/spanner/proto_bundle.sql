CREATE PROTO BUNDLE (
    shipping.v2.Address,
    shipping.v2.Address.Country,
    shipping.v2.Parcel
);
ALTER PROTO BUNDLE INSERT (shipping.v2.Warehouse);
ALTER PROTO BUNDLE UPDATE (shipping.v2.Parcel, shipping.v2.Address);
ALTER PROTO BUNDLE DELETE (shipping.v2.Warehouse);
ALTER PROTO BUNDLE
    INSERT (shipping.v2.Tracking, shipping.v2.Item)
    UPDATE (shipping.v2.Address)
    DELETE (shipping.v2.Parcel);
DROP PROTO BUNDLE;
