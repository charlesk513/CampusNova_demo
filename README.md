# CampusNova Web Demonstration Edition

A lightweight responsive web prototype based on the supplied CampusNova Flutter screen references. It preserves the CampusNova purple/lavender visual identity and provides separate student and lecturer workspaces.

## Access the live demonstration

**Live application:** [https://campusnova-web-demo.onrender.com/](https://campusnova-web-demo.onrender.com/)

Scan the QR code below to open the live demonstration on a phone:

![CampusNova live demo QR code](assets/campusnova_web_demo_qr.png)

The web demo is deployed on Render. The same public link can be opened by lecturers and students on separate devices. The deployed FastAPI service serves the frontend and provides the attendance API and WebSocket relay for cross-device demonstration synchronization. No separate Netlify frontend deployment is required for this setup.

For the best demonstration experience, open the link on the lecturer's computer and on student phones or separate browser profiles. The free Render service may take some time to wake after a period without traffic, so open the application shortly before a presentation.

### Quick live demonstration

1. Open the live application link on the lecturer's device and sign in with a lecturer account below.
2. Open **Attendance**, create a session for a course unit, choose the teaching room and attendance method, then open check-in.
3. Open the same live link on another device and sign in with an eligible student account.
4. Open **Attendance** on the student device. The demo records the student according to the selected demonstration method, and the lecturer's register receives the update through the WebSocket relay.
5. Open checkout from the lecturer's device, verify the checkout updates, close the session and export the CSV spreadsheet.

**Demonstration limitation:** Bluetooth attendance in this web prototype is simulated; it does not perform actual Bluetooth Low Energy scanning or beacon detection. GPS attendance uses demonstration location data, not live GPS geofencing. Attendance data is held in memory by the demo server and can be lost when the service restarts. Do not use this public prototype for real student attendance or confidential records.

## Run locally

Use the local setup when developing, testing changes or demonstrating without relying on the public deployment.

### Option A — Full local demo with cross-device live attendance

This runs the included lightweight FastAPI host and WebSocket attendance relay:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` on the computer. To test from another device on the same Wi-Fi, open `http://YOUR_COMPUTER_LAN_IP:8000` on that device. Cross-device live updates require `server.py` and its WebSocket endpoint.

### Option B — Static preview only

You can preview the frontend without installing dependencies:

```bash
python3 -m http.server 8080
```

Open `http://localhost:8080`. In static-only mode, attendance changes are shared only between tabs/windows in the same browser profile. Cross-device live updates require the FastAPI server and its WebSocket endpoint.

## Demonstration accounts

All accounts use password `demo123`. Student registration numbers follow `2025/BCS/###/PS`, `2025/BSE/###/PS` and `2025/BIT/###/PS` for the three programmes. Lecturer accounts use staff IDs `MUST/001`, `MUST/002` and `MUST/003`; lecturers are not assigned student registration numbers. The three-digit numbers are demonstration identifiers, not real MUST registration records.

| Role | Username | Display name | Student registration number / staff ID | Assigned course units |
|---|---|---|---|---|
| Student · BCS | `charles_bcs` | Kabunga Charles | `2025/BCS/184/PS` | CSC2101, CSC2102, CSC2104, CSC2105, CSC2106, DVS2105, MTH2101 |
| Student · BSE | `joel_bse` | Lugonvu Joel | `2025/BSE/327/PS` | BSE2102, CSC2104, CSC2105, MTH2101 |
| Student · BIT | `talent_bit` | Kihembo Talent | `2025/BIT/592/PS` | BIT2104, CSC2105, DVS2105, MTH2101 |
| Lecturer · BCS | `lecturer_bcs` | Dr. Deborah Natumanya | `MUST/001` | CSC2101, CSC2105 |
| Lecturer · BSE | `lecturer_bse` | Mr. Kenneth Tumwesigye | `MUST/002` | BSE2102, CSC2105 |
| Lecturer · BIT | `lecturer_bit` | Dr. Agnes Nuwagaba | `MUST/003` | BIT2104, DVS2105, MTH2101 |

Choose the matching Student or Lecturer tab before signing in. The username suffix identifies the programme.

## Attendance demonstration flow

1. Sign in as a lecturer and open **Attendance**.
2. Create a session, select the course unit, teaching room and attendance method, then open check-in.
3. Sign in as a student on another browser/device and open **Attendance**.
4. For Bluetooth-mode sessions, the demo automatically records a student when they sign in while the session is active (simulated beacon detection). For GPS-only sessions, the student uses the Check in action. The lecturer's live register receives the new row through the WebSocket relay.
5. At the end of the lecture, the lecturer opens the checkout window.
6. Bluetooth-mode demo sessions automatically record checkout when the student app receives the active checkout state; GPS-only sessions use the student Check out action. The checkout time is added to the student's existing row.
7. The lecturer closes the session and exports the CSV spreadsheet.

The exported spreadsheet columns are: Number, Registration Number, Student Name, Check-in Time and Check-out Time. Rows are ordered chronologically by check-in time.

## Attendance design boundaries

- **GPS geofencing:** the lecturer selects the teaching room. This prototype displays a demonstration grid reference; it does not contain approved MUST building/room coordinates or read a real GPS position. The production app will map each room to its verified coordinate and enforce the configured geofence radius.
- **Bluetooth:** the lecturer's device is intended to act as the nearby attendance beacon. The web prototype simulates this selection and check-in path. Standard browser Bluetooth APIs do not provide a dependable cross-platform way for a web page to advertise as a BLE peripheral. The actual lecturer-device beacon and student discovery should be implemented in the native Flutter application using an appropriate BLE peripheral/advertising implementation and platform permissions.
- **Live transmission:** when deployed with `server.py`, the WebSocket relay broadcasts attendance updates to all connected demo clients, including separate devices. The relay stores sessions in memory and resets when the server restarts; it is for demonstration only, not production persistence.
- **Security:** these are public demonstration accounts with a shared password. Do not use real student records or expose this demo as a production attendance service.

## Other prototype boundaries

The app does not authenticate against the existing CampusNova backend, query the live CampusNova database, call the production NovaAI service, upload files to persistent storage, or connect to MUST timetable services. Academic records, calendar events, discussions and materials remain demonstration data. Replace sample course/timetable values with verified database exports before presenting them as official MUST data.

## Deployment on Render

The live demonstration is hosted at [https://campusnova-web-demo.onrender.com/](https://campusnova-web-demo.onrender.com/). The included `render.yaml` defines the Python web service. The service installs dependencies from `requirements.txt`, starts the FastAPI application with Uvicorn, serves the web frontend and provides `/api/attendance` plus `/ws/attendance` for cross-device demo synchronization.

The frontend and backend are served by the same Render service in this deployment. A separate Netlify frontend is not needed. A static-only host such as GitHub Pages or Netlify can serve the frontend files, but it cannot run this Python WebSocket relay; a split deployment would require the frontend's API and WebSocket URLs to point to a separately hosted backend.

## Project structure

- `index.html` — application shell and sign-in screen
- `styles.css` — CampusNova responsive purple/lavender design system
- `app.js` — demo accounts, navigation, sample academic data and client interactions
- `server.py` — FastAPI static host and cross-device WebSocket attendance relay
- `requirements.txt` — minimal Python dependencies
- `render.yaml` — Render deployment blueprint
- `README.md` — setup and demonstration notes
- `assets/campusnova_web_demo_qr.png` — QR code linking to the live web demonstration

## Programme-specific assignment and shared attendance

The demo assigns course units to each student and lecturer account. Student My Courses, timetable, discussion forum, course resources, registration summary and attendance session visibility are filtered to the signed-in account's assigned course units. Lecturer Teaching, attendance session creation and attendance records are filtered to that lecturer's assigned course units.

The shared course unit across all three programme cohorts is **CSC2105**. **CSC2104** is assigned to BCS and BSE, while the programme-specific units are **CSC2102** for BCS, **BSE2102** for BSE and **BIT2104** for BIT. A lecturer opens one attendance session for CSC2105; students from BCS, BSE and BIT can check into that same session. The lecturer view separates the resulting records into programme-specific BCS, BSE and BIT attendance sheets, each with its own CSV export. A student appears only on the sheet for their programme. Check-in and check-out remain on the same row, ordered by check-in time.

These programme and lecturer assignments are illustrative demo configuration. They have not been imported from or verified against the live MUST registration database or official lecturer workload records. The lightweight demo's client-side role and course filtering is for demonstration, not a production authorization boundary; production enforcement must be performed by the authenticated backend.
