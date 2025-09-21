# MicroSkillMatcher

MicroSkillMatcher is a FastAPI-based job recommendation system integrated with Power BI. It allows users to fetch job recommendations and skill mappings via an API and visualize them in Power BI using dynamic parameters.

---

## 🚀 Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/tngkuanas/DeepFriedSkillMatcher.git
cd DeepFriedSkillMatcher
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run FastAPI Server
```bash
uvicorn app:app --reload --port 8000
```

The API will run locally at:
```
http://127.0.0.1:8000
```

### 5. Test the API
Open your browser and visit:
```
http://127.0.0.1:8000/recommend?state=Selangor&district=&job_title=accountant&skills=python,sql
```

You should see a JSON response. Make sure this works before proceeding to Power BI.

---

## 📊 Power BI Integration

### Step 1: Create Parameters
In Power BI Desktop:
1. Go to **Home > Transform Data**
2. Select **Manage Parameters > New Parameter**
3. Create 4 parameters:
   - **JobTitleInput** (Required)
   - **StateInput** (Required)
   - **DistrictInput** (Optional)
   - **SkillsInput** (Optional)
4. Set **Type** to *Any* and **Suggested Values** to *Any value*
5. Example defaults: `JobTitleInput = accounting`, `StateInput = Selangor`

### Step 2: Create Queries

#### Query 1: Job Recommendations
Paste this code in **Advanced Editor**:
```powerquery
let
    // User inputs
    state = if StateInput = null then "" else StateInput,
    job = if JobTitleInput = null then "" else JobTitleInput,
    district = if DistrictInput = null then "" else DistrictInput,
    skills = if SkillsInput = null then "" else SkillsInput,

    // API URL
    url = "http://127.0.0.1:8000/recommend?state=" & state & "&district=" & district & "&job_title=" & job & "&skills=" & skills & "&top_n=10",
    
    // Get JSON
    Source = Json.Document(Web.Contents(url)),

    // Convert top_jobs list to table
    TopJobsList = try Source[top_jobs] otherwise {},
    TopJobsTable = Table.FromList(TopJobsList, Splitter.SplitByNothing(), null, null, ExtraValues.Error),
    TopJobsExpanded = Table.ExpandRecordColumn(TopJobsTable, "Column1", {"job_title","company","similarity","district","state","descriptions"})
in
    TopJobsExpanded
```

#### Query 2: Skill Mappings
```powerquery
let
    // User inputs
    state = if StateInput = null then "" else StateInput,
    job = if JobTitleInput = null then "" else JobTitleInput,
    district = if DistrictInput = null then "" else DistrictInput,
    skills = if SkillsInput = null then "" else SkillsInput,

    // API URL
    url = "http://127.0.0.1:8000/recommend?state=" & state & "&district=" & district & "&job_title=" & job & "&skills=" & skills & "&top_n=10",

    // Get JSON
    Source = Json.Document(Web.Contents(url)),

    // Convert mapped_df list to table
    MappedList = try Source[mapped_df] otherwise {},
    MappedTable = Table.FromList(MappedList, Splitter.SplitByNothing(), null, null, ExtraValues.Error),
    MappedExpanded = Table.ExpandRecordColumn(MappedTable, "Column1", {"skill","frequency","cert_suggestions"}),

    // Expand cert_suggestions lists into separate rows
    MappedExpandedRows = Table.ExpandListColumn(MappedExpanded, "cert_suggestions")
in
    MappedExpandedRows
```

### Step 3: Apply and Design
1. Click **Close & Apply**
2. You will now see **Query1** (job recommendations) and **Query2** (skill mappings) in your data model.
3. Design Power BI visuals using these queries.
4. For demo, show how to edit parameters in **Transform Data > Edit Parameters** to dynamically refresh results.

---

## ✅ Demo Flow
1. Run FastAPI (`uvicorn app:app --reload --port 8000`)
2. Open Power BI and load queries
3. Show job and skill data populated
4. Demonstrate parameter changes (e.g., change job title/state) and refresh results in Power BI

---

## 📌 Notes
- Keep the FastAPI server running during Power BI usage
- Ensure `requirements.txt` is installed properly
- If port `8000` is blocked, change it in the `uvicorn` command

