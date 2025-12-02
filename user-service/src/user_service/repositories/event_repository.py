"""
Analytics event repository.

WHY separate from user_repository?
- Different access patterns (write-heavy vs read-heavy)
- Different indexes (time-series vs entity lookups)
- Can move to ClickHouse later without touching user_repository

IMPACT: Easier to scale analytics independently
"""

from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Dict
from datetime import datetime, timedelta

class EventRepository:
    """
    Store user events for analytics.
    
    DATA STRUCTURES:
    1. Compound Index: (user_id, created_at DESC)
       - For user activity timeline
       - O(log n) + O(k) where k = results
    
    2. Compound Index: (event_type, created_at DESC)
       - For dashboard queries ("daily registrations")
       - O(log n) + O(k)
    
    3. TTL Index: created_at (expireAfterSeconds: 2592000)
       - Auto-delete events after 30 days
       - WHY? GDPR compliance, storage costs
       - IMPACT: MongoDB background thread deletes automatically
    """
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.user_events
        
        # TODO: Create indexes
        # await self.collection.create_index([("user_id", 1), ("created_at", -1)])
        # await self.collection.create_index([("event_type", 1), ("created_at", -1)])
        # await self.collection.create_index("created_at", expireAfterSeconds=2592000)
    
    async def log_event(self, user_id: str, event_type: str, event_data: dict):
        """
        Log user event.
        
        PSEUDOCODE:
        1. Create event document
        2. Insert with insert_one() (fire-and-forget)
        3. Don't await if not critical (async logging)
        
        WRITE PATTERN:
        - High volume (1000s of events/second)
        - No need for immediate consistency
        
        OPTIMIZATION:
        - Batch inserts: insert_many() instead of insert_one()
        - Use background queue (Celery/arq) for critical path
        
        IMPACT:
        - Synchronous: Adds 5-10ms to every request
        - Asynchronous: No latency penalty
        """
        # TODO:
        # await self.collection.insert_one({
        #     "user_id": user_id,
        #     "event_type": event_type,
        #     "event_data": event_data,
        #     "created_at": datetime.now()
        # })
        pass
    
    async def get_recent_events(self, limit: int = 100) -> List[Dict]:
        """
        Get recent events (admin dashboard).
        
        INDEX USAGE:
        - Uses: event_type + created_at index
        - Sort by created_at DESC (index supports this!)
        
        TIME COMPLEXITY: O(log n + k)
        - log n: Find first result
        - k: Return 100 results
        """
        # TODO:
        # cursor = self.collection.find().sort("created_at", -1).limit(limit)
        # events = []
        # async for doc in cursor:
        #     events.append(doc)
        # return events
        pass
    
    async def get_daily_registrations(self, days: int = 30) -> List[Dict]:
        """
        Get daily registration count (analytics query).
        
        PSEUDOCODE (MongoDB Aggregation Pipeline):
        1. $match: Filter event_type = "registration", date > 30 days ago
        2. $group: Group by date, count events
        3. $sort: Sort by date DESC
        4. $limit: Return last 30 days
        
        WHY Aggregation Pipeline?
        - Server-side processing (don't transfer 100k events to app!)
        - Uses indexes efficiently
        - Powerful operators ($group, $project, $sort)
        
        TIME COMPLEXITY: O(n) for matched documents
        - Can't optimize further without pre-aggregated tables
        - For real-time analytics, use ClickHouse (OLAP DB)
        
        ALTERNATIVE:
        - Pre-aggregate daily (cron job)
        - Store in "daily_stats" collection
        - Dashboard queries become O(1)!
        """
        # TODO:
        # pipeline = [
        #     {"$match": {
        #         "event_type": "registration",
        #         "created_at": {"$gte": datetime.now() - timedelta(days=days)}
        #     }},
        #     {"$group": {
        #         "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
        #         "count": {"$sum": 1}
        #     }},
        #     {"$sort": {"_id": -1}},
        #     {"$limit": days}
        # ]
        # return await self.collection.aggregate(pipeline).to_list(length=days)
        pass
    
    async def get_failed_login_attempts(self, hours: int = 1, threshold: int = 5) -> List[Dict]:
        """
        Find users with excessive failed logins (security monitoring).
        
        USE CASE:
        - Detect brute-force attacks
        - Trigger account lockout
        - Alert security team
        
        AGGREGATION PIPELINE:
        1. Match: event_type = "login_failure", last 1 hour
        2. Group by user_id, count attempts
        3. Match: count > 5
        4. Sort by count DESC
        
        IMPACT:
        - Prevents account takeover
        - Identifies compromised passwords
        - Compliance (SOC 2 requirement)
        """
        # TODO: (Aggregation pipeline)
        pass
