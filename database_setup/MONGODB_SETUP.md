# MongoDB Database Setup for Manufacturing Deviation Management

## Overview
MongoDB is recommended for this application due to its flexibility in handling complex document structures, excellent scalability, and native support for JSON-like data which aligns perfectly with our deviation records and AI analysis results.

## Why MongoDB for This Use Case

### 1. Document Structure Flexibility
- Deviation records have varying fields based on type
- AI analysis results are complex nested objects
- Approval chains differ by deviation type
- Audit trail entries have variable metadata

### 2. Scalability Requirements
- Manufacturing plants generate thousands of deviations
- Real-time analytics on large datasets
- Need for efficient time-series queries
- Geographic distribution across multiple plants

### 3. Integration Capabilities
- Native support for complex queries
- Excellent aggregation framework for analytics
- Built-in replication and sharding
- Flexible schema evolution

## Database Schema Design

### 1. Deviations Collection
```javascript
{
  _id: ObjectId,
  deviation_id: "DEV-20240416-001",
  type: "Process Parameter",
  urgency: "High",
  plant_line: "Plant A - Line 1",
  product_batch: "PROD-001-1234",
  parameter_affected: "Temperature",
  current_value: "72.5",
  requested_value: "75.0",
  justification: "Equipment sensor calibration issue requires temporary adjustment",
  expected_duration: 24,
  impact_areas: ["Quality", "Safety"],
  status: "Pending Approval",
  created_date: ISODate("2024-04-16T10:30:00Z"),
  created_by: "john.smith",
  due_date: ISODate("2024-04-17T10:30:00Z"),
  risk_score: 7,
  ai_analysis: {
    risk_assessment: {
      overall_score: 7,
      quality_risk: 8,
      safety_risk: 6,
      delivery_risk: 5,
      compliance_risk: 8
    },
    recommendations: [
      "Implement additional quality checks",
      "Document all parameter changes"
    ],
    compliance_status: "Conditional",
    estimated_impact: "$35,000"
  },
  compliance_mapping: {
    applicable_regulations: ["FSSAI-2.1.1", "ISO-9001-8.2.3"],
    risk_level: "Medium",
    approval_requirements: ["Quality Head", "Plant Manager"]
  },
  approval_chain: [
    "Production Supervisor",
    "Quality Head", 
    "Plant Manager"
  ],
  current_approver: "Quality Head",
  approval_history: [
    {
      approver: "Production Supervisor",
      decision: "Approve",
      comments: "Temporary adjustment acceptable",
      timestamp: ISODate("2024-04-16T11:00:00Z")
    }
  ],
  metadata: {
    source_system: "MES",
    automated_risk_score: true,
    external_references: ["MES-ALERT-1234"]
  }
}
```

### 2. Users Collection
```javascript
{
  _id: ObjectId,
  username: "john.smith",
  full_name: "John Smith",
  email: "john.smith@company.com",
  role: "Production Supervisor",
  department: "Production",
  plant: "Plant A",
  permissions: [
    "create_deviation",
    "view_dashboard",
    "approve_deviations"
  ],
  approval_authority: {
    max_risk_level: 6,
    deviation_types: ["Process Parameter", "Machine Calibration"],
    monetary_limit: 50000
  },
  profile: {
    employee_id: "EMP001",
    hire_date: ISODate("2020-01-15T00:00:00Z"),
    training_completed: [
      {
        course: "FSSAI Compliance",
        completion_date: ISODate("2024-01-15T00:00:00Z"),
        expiry_date: ISODate("2025-01-15T00:00:00Z")
      }
    ]
  },
  preferences: {
    notifications: ["email", "sms"],
    language: "en",
    timezone: "UTC+5:30"
  },
  created_at: ISODate("2020-01-15T00:00:00Z"),
  last_login: ISODate("2024-04-16T09:00:00Z"),
  is_active: true
}
```

### 3. Audit Trail Collection
```javascript
{
  _id: ObjectId,
  deviation_id: "DEV-20240416-001",
  action: "approval",
  actor: "sarah.johnson",
  actor_role: "Quality Head",
  timestamp: ISODate("2024-04-16T14:30:00Z"),
  details: {
    decision: "Approve",
    comments: "Risk mitigation measures acceptable",
    conditions: [
      "Increased monitoring frequency",
      "Daily quality reports"
    ],
    previous_status: "Pending Quality Review",
    new_status: "Pending Plant Manager"
  },
  system_context: {
    ip_address: "192.168.1.100",
    user_agent: "Mozilla/5.0...",
    session_id: "sess_123456789",
    api_endpoint: "/api/deviations/DEV-20240416-001/approve"
  },
  metadata: {
    automated: false,
    ai_assisted: true,
    risk_score_at_time: 7,
    compliance_flags: []
  }
}
```

### 4. SOP Documents Collection
```javascript
{
  _id: ObjectId,
  title: "SOP-QA-001: Temperature Control Procedures",
  document_type: "sop",
  category: "Quality Assurance",
  version: "2.1",
  effective_date: ISODate("2024-01-01T00:00:00Z"),
  review_date: ISODate("2024-12-31T00:00:00Z"),
  content: "Full document text content...",
  metadata: {
    department: "Quality Assurance",
    author: "Quality Team",
    approval_required: true,
    regulatory_references: ["FSSAI-2.1.1", "HACCP-CCP-2"],
    applicable_plants: ["Plant A", "Plant B"],
    language: "en"
  },
  search_vector: [0.1, 0.2, 0.3, ...], // For hybrid search
  tags: ["temperature", "quality", "fssai", "sop"],
  file_path: "/documents/sops/SOP-QA-001.pdf",
  file_size: 1024000,
  checksum: "sha256:abc123...",
  created_at: ISODate("2024-01-01T00:00:00Z"),
  updated_at: ISODate("2024-04-01T00:00:00Z"),
  is_active: true
}
```

## MongoDB Setup Instructions

### 1. Installation
```bash
# Ubuntu/Debian
sudo apt-get install -y mongodb

# CentOS/RHEL
sudo yum install -y mongodb

# macOS
brew install mongodb

# Windows
# Download from MongoDB website
```

### 2. Start MongoDB Service
```bash
# Linux/macOS
sudo systemctl start mongod
sudo systemctl enable mongod

# Windows
net start MongoDB
```

### 3. Create Database and Collections
```javascript
// Connect to MongoDB
mongo

// Create database
use manufacturing_deviation

// Create collections with indexes
db.createCollection("deviations")
db.createCollection("users")
db.createCollection("audit_trail")
db.createCollection("sop_documents")
db.createCollection("compliance_references")
```

### 4. Create Indexes for Performance
```javascript
// Deviations collection indexes
db.deviations.createIndex({ "deviation_id": 1 }, { unique: true })
db.deviations.createIndex({ "status": 1 })
db.deviations.createIndex({ "created_by": 1 })
db.deviations.createIndex({ "created_date": -1 })
db.deviations.createIndex({ "plant_line": 1, "status": 1 })
db.deviations.createIndex({ "risk_score": 1 })
db.deviations.createIndex({ "type": 1, "urgency": 1 })

// Compound index for dashboard queries
db.deviations.createIndex({ 
  "status": 1, 
  "created_date": -1, 
  "plant_line": 1 
})

// Users collection indexes
db.users.createIndex({ "username": 1 }, { unique: true })
db.users.createIndex({ "role": 1 })
db.users.createIndex({ "department": 1 })
db.users.createIndex({ "plant": 1, "is_active": 1 })

// Audit trail indexes
db.audit_trail.createIndex({ "deviation_id": 1 })
db.audit_trail.createIndex({ "timestamp": -1 })
db.audit_trail.createIndex({ "actor": 1, "timestamp": -1 })
db.audit_trail.createIndex({ "action": 1, "timestamp": -1 })

// SOP documents indexes
db.sop_documents.createIndex({ "document_type": 1 })
db.sop_documents.createIndex({ "category": 1 })
db.sop_documents.createIndex({ "tags": 1 })
db.sop_documents.createIndex({ "effective_date": -1 })

// Text search index for documents
db.sop_documents.createIndex({ 
  "title": "text", 
  "content": "text", 
  "tags": "text" 
}, {
  weights: {
    "title": 10,
    "tags": 5,
    "content": 1
  }
})
```

## Python Integration

### 1. Install MongoDB Driver
```bash
pip install pymongo[srv]
```

### 2. Database Connection Class
```python
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from typing import Optional, Dict, List
import os
from datetime import datetime

class MongoDBManager:
    def __init__(self):
        self.connection_string = os.getenv('MONGODB_CONNECTION_STRING')
        self.database_name = os.getenv('MONGODB_DATABASE', 'manufacturing_deviation')
        self.client = None
        self.db = None
    
    def connect(self):
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.database_name]
            # Test connection
            self.client.admin.command('ping')
            print("Connected to MongoDB successfully")
            return True
        except ConnectionFailure as e:
            print(f"Failed to connect to MongoDB: {e}")
            return False
    
    def disconnect(self):
        if self.client:
            self.client.close()
    
    def get_collection(self, collection_name: str):
        if not self.db:
            raise Exception("Database not connected. Call connect() first.")
        return self.db[collection_name]
    
    # Deviation operations
    def create_deviation(self, deviation_data: Dict) -> str:
        collection = self.get_collection('deviations')
        result = collection.insert_one(deviation_data)
        return str(result.inserted_id)
    
    def get_deviation(self, deviation_id: str) -> Optional[Dict]:
        collection = self.get_collection('deviations')
        return collection.find_one({'deviation_id': deviation_id})
    
    def get_pending_approvals(self, user_role: str, plant: str = None) -> List[Dict]:
        collection = self.get_collection('deviations')
        query = {
            'status': {'$regex': f'Pending {user_role}'},
            'current_approver': {'$exists': True}
        }
        if plant:
            query['plant_line'] = {'$regex': plant}
        
        return list(collection.find(query).sort('created_date', -1))
    
    def update_deviation_status(self, deviation_id: str, status: str, approver: str, comments: str = ""):
        collection = self.get_collection('deviations')
        
        # Add to approval history
        approval_record = {
            'approver': approver,
            'decision': status,
            'comments': comments,
            'timestamp': datetime.utcnow()
        }
        
        update_data = {
            '$push': {'approval_history': approval_record},
            '$set': {'status': status}
        }
        
        # Determine next approver or final status
        deviation = self.get_deviation(deviation_id)
        if deviation and status == 'Approve':
            approval_chain = deviation.get('approval_chain', [])
            current_index = approval_chain.index(approver) if approver in approval_chain else -1
            
            if current_index >= 0 and current_index < len(approval_chain) - 1:
                next_approver = approval_chain[current_index + 1]
                update_data['$set']['current_approver'] = next_approver
                update_data['$set']['status'] = f'Pending {next_approver}'
            else:
                update_data['$set']['status'] = 'Approved'
                update_data['$set']['current_approver'] = None
                update_data['$set']['approved_date'] = datetime.utcnow()
        else:
            update_data['$set']['status'] = 'Rejected'
            update_data['$set']['current_approver'] = None
        
        collection.update_one({'deviation_id': deviation_id}, update_data)
    
    # User operations
    def create_user(self, user_data: Dict) -> str:
        collection = self.get_collection('users')
        result = collection.insert_one(user_data)
        return str(result.inserted_id)
    
    def get_user(self, username: str) -> Optional[Dict]:
        collection = self.get_collection('users')
        return collection.find_one({'username': username})
    
    # Audit trail operations
    def log_audit_event(self, audit_data: Dict):
        collection = self.get_collection('audit_trail')
        audit_data['timestamp'] = datetime.utcnow()
        collection.insert_one(audit_data)
    
    def get_audit_trail(self, deviation_id: str) -> List[Dict]:
        collection = self.get_collection('audit_trail')
        return list(collection.find({'deviation_id': deviation_id}).sort('timestamp', -1))
```

## Environment Configuration

### .env File Setup
```env
# MongoDB Configuration
MONGODB_CONNECTION_STRING=mongodb://localhost:27017
MONGODB_DATABASE=manufacturing_deviation

# For MongoDB Atlas (Cloud)
# MONGODB_CONNECTION_STRING=mongodb+srv://username:password@cluster.mongodb.net/manufacturing_deviation?retryWrites=true&w=majority

# Application Configuration
MONGODB_COLLECTION_DEVIATIONS=deviations
MONGODB_COLLECTION_USERS=users
MONGODB_COLLECTION_AUDIT=audit_trail
MONGODB_COLLECTION_SOPS=sop_documents
```

## Data Migration

### 1. From Session State to MongoDB
```python
def migrate_session_to_mongodb():
    """Migrate existing session state data to MongoDB"""
    db = MongoDBManager()
    if db.connect():
        try:
            # Migrate deviations
            if hasattr(st.session_state, 'deviations'):
                for deviation in st.session_state.deviations:
                    db.create_deviation(deviation)
                print(f"Migrated {len(st.session_state.deviations)} deviations")
            
            # Migrate users
            if hasattr(st.session_state, 'users'):
                for user in st.session_state.users:
                    db.create_user(user)
                print(f"Migrated {len(st.session_state.users)} users")
                
        except Exception as e:
            print(f"Migration error: {e}")
        finally:
            db.disconnect()
```

## Performance Optimization

### 1. Connection Pooling
```python
from pymongo import MongoClient
from pymongo.pool import PoolOptions

# Connection pool configuration
pool_options = PoolOptions(
    max_pool_size=50,
    min_pool_size=5,
    max_idle_time_ms=30000,
    wait_queue_timeout_ms=5000,
    retry_writes=True,
    w='majority'
)

client = MongoClient(
    connection_string,
    pool_options=pool_options
)
```

### 2. Read Preferences
```python
# For dashboard queries (can tolerate slightly stale data)
db.deviations.find().read_preference('secondaryPreferred')

# For approval decisions (need latest data)
db.deviations.find().read_preference('primary')
```

### 3. Write Concerns
```python
# For critical operations (audit trail, approvals)
db.audit_trail.insert_one(audit_data, write_concern={'w': 'majority', 'j': True})

# For analytics (can be eventually consistent)
db.analytics.insert_one(analytics_data, write_concern={'w': 1})
```

## Backup and Recovery

### 1. Backup Strategy
```bash
# Daily backup
mongodump --db manufacturing_deviation --out /backup/daily/$(date +%Y%m%d)

# Hourly incremental backup
mongodump --db manufacturing_deviation --query '{"timestamp":{"$gte":{"$date":"'$(date -d '1 hour ago' -Iseconds)'"}}}' --out /backup/incremental/$(date +%Y%m%d_%H)
```

### 2. Recovery Procedures
```bash
# Restore from backup
mongorestore --db manufacturing_deviation /backup/daily/20240416/manufacturing_deviation

# Point-in-time recovery (if using oplog)
mongorestore --oplogReplay --oplogLimit 1713273600:1 /backup/oplog/
```

## Monitoring and Maintenance

### 1. MongoDB Monitoring
```javascript
// Database statistics
db.stats()
db.deviations.stats()
db.deviations.getIndexes()

// Query performance
db.deviations.find({"status": "Pending Approval"}).explain("executionStats")

// Index usage
db.deviations.aggregate([{$indexStats: {}}])
```

### 2. Automated Maintenance
```python
# Archive old deviations
def archive_old_deviations():
    cutoff_date = datetime.utcnow() - timedelta(days=365*3)  # 3 years
    db.deviations.update_many(
        {"created_date": {"$lt": cutoff_date}},
        {"$set": {"archived": True}}
    )

# Clean up old audit logs
def cleanup_old_audit_logs():
    cutoff_date = datetime.utcnow() - timedelta(days=365*5)  # 5 years
    db.audit_trail.delete_many({"timestamp": {"$lt": cutoff_date}})
```

This MongoDB setup provides a robust, scalable foundation for the manufacturing deviation management system with excellent query performance and flexibility for complex document structures.
