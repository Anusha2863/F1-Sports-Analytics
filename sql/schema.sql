CREATE TABLE drivers(id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE constructors(id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE circuits(id TEXT PRIMARY KEY, name TEXT NOT NULL, countryId TEXT);
CREATE TABLE races(id INTEGER PRIMARY KEY, year INTEGER NOT NULL, round INTEGER NOT NULL, date TEXT, circuitId TEXT REFERENCES circuits(id));
CREATE TABLE results(raceId INTEGER REFERENCES races(id), positionDisplayOrder INTEGER, positionNumber INTEGER, positionText TEXT, driverId TEXT REFERENCES drivers(id), constructorId TEXT REFERENCES constructors(id), gridPositionNumber INTEGER, laps INTEGER, points REAL, PRIMARY KEY(raceId,positionDisplayOrder));
CREATE TABLE qualifying(raceId INTEGER REFERENCES races(id), positionDisplayOrder INTEGER, positionNumber INTEGER, driverId TEXT REFERENCES drivers(id), PRIMARY KEY(raceId,positionDisplayOrder));
CREATE TABLE pit_stops(raceId INTEGER REFERENCES races(id), driverId TEXT REFERENCES drivers(id), stop INTEGER, lap INTEGER, timeMillis INTEGER);
CREATE TABLE driver_standings(year INTEGER, positionDisplayOrder INTEGER, positionNumber INTEGER, driverId TEXT REFERENCES drivers(id), points REAL, championshipWon INTEGER, PRIMARY KEY(year,positionDisplayOrder));
CREATE TABLE constructor_standings(year INTEGER, positionDisplayOrder INTEGER, positionNumber INTEGER, constructorId TEXT REFERENCES constructors(id), engineManufacturerId TEXT, points REAL, championshipWon INTEGER, PRIMARY KEY(year,positionDisplayOrder));
