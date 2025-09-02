import asyncio
import json
import os
from app.db.session import async_session
from app.db.models import Event
from app.services.normalize import normalize_event

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), '../../..', 'sample_data', 'sample_events.json')

async def main():
    with open(SAMPLE_PATH, 'r') as f:
        events = json.load(f)
    async with async_session() as session:
        for raw in events:
            norm = normalize_event(raw)
            if norm:
                e = Event(**norm)
                session.add(e)
        await session.commit()
    print(f"Seeded {len(events)} events.")

if __name__ == "__main__":
    asyncio.run(main())
