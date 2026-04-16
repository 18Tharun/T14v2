# Sample Data for Manufacturing Deviation MVP

This directory contains sample data generated for the manufacturing deviation management system demo.

## Files Generated

### 1. deviations.json
Contains 15 sample deviation records with realistic manufacturing scenarios including:
- Process parameter deviations
- Machine calibration issues
- Quality tolerance relaxations
- Supplier material exceptions
- Maintenance deferrals
- Production re-routing requests

Each deviation includes:
- Complete workflow information
- AI analysis results
- Risk assessment scores
- Compliance references
- Approval history

### 2. sops.json
Contains sample Standard Operating Procedures (SOPs) for:
- Temperature control in food processing
- Machine calibration requirements
- FSSAI regulation excerpts

These documents are structured for RAG ingestion and provide the knowledge base for AI compliance assistance.

### 3. users.json
Contains user profile data for 6 different roles:
- Plant Manager
- Quality Head
- Production Supervisor
- Engineering Lead
- Supply Chain Lead
- Compliance Officer

## Usage

The sample data is automatically loaded when you run the main application. You can also:

1. **Generate New Data**: Use the Admin Panel in the sidebar to generate additional sample deviations
2. **Clear Data**: Reset all data and start fresh
3. **Reload Data**: Restore the initial sample dataset

## Data Characteristics

### Deviation Types Distribution
- Process Parameter: 25%
- Machine Calibration: 20%
- Quality Tolerance: 20%
- Supplier Material: 15%
- Maintenance Deferral: 10%
- Production Re-routing: 10%

### Risk Score Distribution
- Low Risk (1-3): 30%
- Medium Risk (4-6): 40%
- High Risk (7-8): 20%
- Critical Risk (9-10): 10%

### Status Distribution
- Draft: 20%
- Pending Approval: 30%
- Approved: 25%
- Rejected: 15%
- Closed: 10%

## Realistic Features

The sample data includes realistic manufacturing scenarios with:
- Proper FSSAI regulation references
- Industry-standard compliance codes
- Realistic parameter values and ranges
- Appropriate business justifications
- Multi-dimensional risk assessments
- Complete audit trails

This data enables comprehensive demonstration of all AI systems and workflow features in the MVP.
