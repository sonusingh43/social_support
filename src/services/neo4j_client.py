from neo4j import GraphDatabase
import os
NEO_URI = os.getenv('NEO4J_URI','bolt://localhost:7687')
NEO_USER = os.getenv('NEO4J_USER','neo4j')
NEO_PASS = os.getenv('NEO4J_PASS','demo')

class Neo4jClient:
    def __init__(self):
        try:
            self.driver = GraphDatabase.driver(NEO_URI, auth=(NEO_USER, NEO_PASS))
        except Exception:
            self.driver = None

    def upsert_person(self, application_id: str, person: dict):
        # lightweight stub for prototype
        if self.driver is None:
            return {'conflict': False}
        name = person.get('name')
        idnum = person.get('id_number') or f"temp_{application_id}_{name}"
        dob = person.get('dob')
        query = """MERGE (p:Person {id_number: $idnum})
        ON CREATE SET p.names = [$name], p.dobs = [$dob], p.appls = [$app]
        ON MATCH SET p.names = CASE WHEN NOT $name IN p.names THEN p.names + $name ELSE p.names END
        RETURN p.names as names, p.dobs as dobs, p.id_number as id_number"""
        with self.driver.session() as s:
            res = s.run(query, idnum=idnum, name=name, dob=dob, app=application_id)
            rec = res.single()
            if rec:
                names = rec['names'] or []
                conflict = False
                conflict_detail = None
                if name and any(name.lower() not in n.lower() for n in names if n):
                    conflict = True
                    conflict_detail = {'reason':'name_mismatch','existing_names':names,'new_name':name}
                return {'conflict': conflict, 'conflict_detail': conflict_detail or {}}
        return {'conflict': False}
