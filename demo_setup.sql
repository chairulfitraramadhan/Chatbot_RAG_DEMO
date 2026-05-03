-- Script Data Dummy untuk Demo TAG & Sensor
CREATE TABLE IF NOT EXISTS live_sensors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sensor_name VARCHAR(100),
    type VARCHAR(50),
    value FLOAT,
    unit VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tag (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tag VARCHAR(50) UNIQUE,
    `values` FLOAT,
    comment VARCHAR(255)
);

-- Isi Data Dummy Sensor
INSERT INTO live_sensors (sensor_name, type, value, unit) VALUES 
('Sterilizer Temperature 01', 'temperature', 105.5, 'C'),
('Sterilizer Pressure 01', 'pressure', 3.2, 'Bar');

-- Isi Data Dummy TAG (Sesuai Use Case)
INSERT INTO tag (tag, `values`, comment) VALUES 
('DB1.X1', 19, 'tag press station'),
('DB1.X2', 45, 'boiler feed water pump'),
('PLC_01_TEMP', 98, 'digester temperature');
