-- Add latitude and longitude columns to cities table
ALTER TABLE cities 
ADD latitude DECIMAL(10, 8) NULL,
    longitude DECIMAL(11, 8) NULL;

-- Add city-based columns to routes table
ALTER TABLE routes 
ADD from_city_id UNIQUEIDENTIFIER NULL,
    to_city_id UNIQUEIDENTIFIER NULL,
    via_cities NVARCHAR(MAX) NULL;

-- Add foreign key constraints for routes table
ALTER TABLE routes 
ADD CONSTRAINT fk_routes_from_city 
    FOREIGN KEY (from_city_id) REFERENCES cities(id),
    CONSTRAINT fk_routes_to_city 
    FOREIGN KEY (to_city_id) REFERENCES cities(id);
