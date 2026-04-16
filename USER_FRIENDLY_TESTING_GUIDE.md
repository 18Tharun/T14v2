# User-Friendly Testing Guide - Manufacturing Deviation Management

## Quick Start for Non-Domain Experts

This guide helps you test the manufacturing deviation management system even if you're not familiar with manufacturing processes. Follow these step-by-step instructions to demonstrate all features.

## What This System Does

Imagine you're managing a **food manufacturing plant** where sometimes you need to temporarily change production parameters (like temperature, pressure, etc.) from the standard settings. This system helps you:

1. **Request Deviations** - Ask permission to change parameters
2. **Get AI Assistance** - Get smart recommendations about risks and compliance
3. **Multi-Level Approval** - Different managers must approve based on risk level
4. **Track Everything** - Complete audit trail for regulatory compliance

## 🚀 Quick Test (5 Minutes)

### Step 1: Start the Application
```bash
streamlit run app/main_app.py
```
Open your browser to the URL shown (usually http://localhost:8501)

### Step 2: Explore the Dashboard
- Look at the **Dashboard** tab
- You'll see sample deviations already loaded
- Notice the metrics: Active Deviations, Pending Approvals, High Risk Items

### Step 3: Create Your First Deviation
1. Click **"Create Deviation"** tab
2. Fill in the form with these sample values:
   - **Deviation Type**: "Process Parameter"
   - **Plant/Line**: "Plant A - Line 1" 
   - **Product/Batch**: "TEST-001"
   - **Parameter Affected**: "Temperature"
   - **Current Value**: "72"
   - **Requested Value**: "75"
   - **Business Justification**: "Equipment sensor needs recalibration, temporary adjustment required"
   - **Expected Duration**: "24" (hours)

3. Click **"Submit Deviation"**

### Step 4: See AI Analysis
After submitting, notice how the system:
- Automatically calculates a **risk score**
- Shows **AI recommendations**
- Suggests **approval requirements**

### Step 5: Test Approval Workflow
1. Click **"Approval Queue"** tab
2. You'll see deviations waiting for approval
3. Click **"Approve"** on any deviation
4. Add a comment like: "Approved with increased monitoring"
5. See how the status changes and moves to next approver

## 🎯 Detailed Testing Scenarios

### Scenario 1: Low-Risk Temperature Deviation
**Purpose**: Test simple workflow with minimal approvals

**Steps**:
1. Create deviation with:
   - Type: "Process Parameter"
   - Urgency: "Low"
   - Parameter: "Temperature"
   - Change: 70°C → 72°C
   - Justification: "Minor adjustment for product consistency"

**Expected Results**:
- Risk score: 2-4 (Low)
- Approval chain: 2 people only
- Quick approval process

### Scenario 2: High-Risk Safety Deviation
**Purpose**: Test complex workflow with multiple approvals

**Steps**:
1. Create deviation with:
   - Type: "Quality Tolerance"
   - Urgency: "Critical"
   - Parameter: "pH Level"
   - Change: 4.5 → 5.2
   - Justification: "Raw material quality variation, temporary adjustment needed"

**Expected Results**:
- Risk score: 8-10 (Critical)
- Approval chain: 4-5 people
- AI shows detailed risk analysis

### Scenario 3: Supplier Material Issue
**Purpose**: Test supply chain integration

**Steps**:
1. Create deviation with:
   - Type: "Supplier Material"
   - Urgency: "High"
   - Parameter: "Moisture Content"
   - Change: "Standard supplier → Alternative supplier"
   - Justification: "Primary supplier delivery delay, need alternative material"

**Expected Results**:
- Different approval chain (includes Supply Chain Lead)
- Compliance mapping to material regulations
- Risk assessment includes supply chain impact

## 🤖 AI Assistant Testing

### Test Compliance Questions
1. Click **"AI Assistant"** tab
2. Try these sample questions:

**Food Safety Questions**:
- "What are the temperature requirements for pasteurization?"
- "What pH levels are required for dairy products?"
- "How long can food be held at room temperature?"

**Process Questions**:
- "What is the calibration schedule for temperature sensors?"
- "How often should pressure gauges be checked?"
- "What are the documentation requirements for deviations?"

**Regulatory Questions**:
- "What FSSAI regulations apply to temperature control?"
- "How long must deviation records be kept?"
- "What audit requirements exist for manufacturing?"

**Expected Results**:
- AI provides answers with citations
- Shows relevant regulation sections
- Includes practical implementation guidance

## 📊 Analytics Testing

### View Dashboard Metrics
1. Click **"Analytics"** tab
2. Look for:
   - **Deviation Trends**: Which types are most common?
   - **Risk Distribution**: How many high-risk vs low-risk?
   - **Approval Times**: How long do approvals take?
   - **Compliance Status**: Are we meeting requirements?

### Test Different User Roles
1. In the sidebar, change your role:
   - **Plant Manager**: Can approve high-risk items
   - **Quality Head**: Focus on compliance and safety
   - **Production Supervisor**: Handle day-to-day deviations
   - **Compliance Officer**: Audit and regulatory focus

## 🔧 Advanced Testing

### Test Sample Data Generation
1. In the sidebar, click **"Generate New Sample Data"**
2. See how 5 new realistic deviations are added
3. Notice the variety of scenarios and risk levels

### Test Document Upload (RAG System)
1. Click **"Create Deviation"** tab
2. Upload a PDF with manufacturing content
3. Click **"Ingest into Pinecone"**
4. Then test the AI Assistant with questions about your document

### Test Audit Trail
1. Create a deviation
2. Process it through approval workflow
3. Click on any deviation to see complete history
4. Notice all actions, timestamps, and comments are tracked

## 🎨 UI Features to Explore

### Dashboard Features
- **Real-time Metrics**: See current system status
- **Recent Deviations Table**: Sort and filter records
- **Risk Indicators**: Color-coded risk levels
- **Status Badges**: Quick visual status identification

### Form Features
- **Smart Validation**: Form checks for required fields
- **Dynamic Fields**: Different fields based on deviation type
- **AI Assistance**: Get help while filling forms
- **Preview Mode**: See how data will be processed

### Approval Features
- **One-Click Actions**: Quick approve/reject buttons
- **Bulk Actions**: Process multiple items
- **Comment System**: Add approval justifications
- **Delegation**: Forward to other approvers if needed

## 🚨 Common Testing Issues & Solutions

### Issue: "API Key Required"
**Solution**: 
1. Check `.env` file has valid Azure OpenAI key
2. Verify Pinecone API key is set
3. Restart the application

### Issue: "No Data Showing"
**Solution**:
1. Click **"Load Initial Data"** in admin panel
2. Or click **"Generate Sample Data"**
3. Refresh the page

### Issue: "AI Assistant Not Working"
**Solution**:
1. Check internet connection
2. Verify Azure OpenAI endpoint is correct
3. Try a simple question first

### Issue: "Approval Not Working"
**Solution**:
1. Make sure you're using the right user role
2. Check if deviation is in your approval queue
3. Verify you have permission for that deviation type

## 📋 Testing Checklist

### Basic Functionality
- [ ] Dashboard loads with metrics
- [ ] Can create new deviation
- [ ] AI analysis appears automatically
- [ ] Approval workflow works
- [ ] Status updates correctly

### AI Features
- [ ] AI Assistant answers questions
- [ ] Compliance citations appear
- [ ] Risk assessment works
- [ ] Recommendations are helpful

### User Experience
- [ ] Forms are easy to understand
- [ ] Navigation between tabs works
- [ ] Data persists correctly
- [ ] Error messages are helpful

### Role Testing
- [ ] Different roles see different data
- [ ] Approval chains work correctly
- [ ] Access control is enforced
- [ ] Audit trail is complete

## 🎯 Demo Script for Presentations

### 2-Minute Quick Demo
1. **Dashboard Overview** (30 seconds)
   - Show metrics and recent deviations
   - Explain risk scoring system

2. **Create Deviation** (45 seconds)
   - Fill out form quickly
   - Show AI analysis automatically
   - Explain risk assessment

3. **Approval Process** (30 seconds)
   - Show approval queue
   - Process one approval
   - Explain workflow routing

4. **AI Assistant** (15 seconds)
   - Ask one compliance question
   - Show RAG response with citations

### 5-Minute Comprehensive Demo
Add to quick demo:
1. **Multiple Scenarios**: Show low, medium, high risk examples
2. **Role Switching**: Demonstrate different user perspectives
3. **Analytics**: Show trends and insights
4. **Document Upload**: Show RAG document ingestion
5. **Audit Trail**: Show complete compliance tracking

## 💡 Pro Tips for Testing

### For Realistic Testing
- Use real manufacturing terminology
- Think about actual business constraints
- Consider regulatory requirements
- Test edge cases and error conditions

### For Impressive Demos
- Prepare scenarios in advance
- Use the AI Assistant for complex questions
- Show different user roles and permissions
- Demonstrate audit and compliance features

### For Finding Issues
- Try invalid data in forms
- Test with missing required fields
- Attempt unauthorized actions
- Check error handling and messages

This guide helps anyone test and demonstrate the system effectively, even without deep manufacturing domain knowledge. The key is to follow the scenarios and observe how the AI and workflow systems respond to different situations.
