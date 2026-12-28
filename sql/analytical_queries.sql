-- Driver wins
SELECT d.name, COUNT(DISTINCT r.raceId) wins FROM results r JOIN drivers d ON d.id=r.driverId WHERE r.positionNumber=1 GROUP BY d.id, d.name ORDER BY wins DESC LIMIT 10;
-- Constructor points (official standings, 1958+)
SELECT c.name, SUM(s.points) points FROM constructor_standings s JOIN constructors c ON c.id=s.constructorId GROUP BY c.id, c.name ORDER BY points DESC LIMIT 10;
-- Races per season
SELECT year, COUNT(*) races FROM races GROUP BY year ORDER BY year;
-- Pole-to-win share
SELECT AVG(CASE WHEN gridPositionNumber=1 THEN 1.0 ELSE 0 END) FROM results WHERE positionNumber=1 AND gridPositionNumber IS NOT NULL;
-- Validation: duplicate keys (expect no rows)
SELECT raceId, positionDisplayOrder, COUNT(*) FROM results GROUP BY raceId, positionDisplayOrder HAVING COUNT(*)>1;
