🚦 SmartPath – Clear & Simple Explanation

SmartPath is a traffic simulation project built with Streamlit + Python.
It shows how AI can help manage traffic and support emergency vehicles like ambulances.

The system works inside a 10×14 grid, where:

🚗 Cars move automatically

🔥 Incidents (accidents) appear

🚑 Ambulances find the shortest path

🟩 Road turns green for the ambulance (Green Corridor)

This makes it easy to visualize how smart traffic systems help in real life.

✨ Features
🚗 1. Live Traffic Simulation

This part shows moving cars in the grid.

Cars move automatically in different directions

They avoid crashing into one another

The simulation can be started, paused, or reset

You can change the speed (slow/fast)

👉 Basically: You see traffic moving live on the screen.

🔥 2. Incident / Accident Management

This part simulates accidents on the road.

You can create an accident manually

The system can also create random accidents

Incidents appear as 🔥 in the grid

Cars stop moving if they reach an incident

Old incidents disappear after some time

👉 This helps show how accidents affect traffic flow.

🚑 3. Ambulance + Green Corridor

This is the main highlight of the project.

You give a start and end point

Ambulance (🚑) will find the shortest path

The system highlights a Green Corridor (🟩)

Ambulance moves through traffic automatically

It reaches the accident and clears the incident

👉 This shows how a smart city system clears the path for an ambulance.

🧠 Why This Project Is Useful

Helps demonstrate Smart Traffic Concepts

Shows how AI supports emergency vehicles

Simulates real-world traffic behaviour in a simple grid

Good for college projects, hackathons, and Smart City models

📌 Summary in Just One Line

SmartPath is a mini smart-city traffic control system that handles traffic, detects accidents, and clears a green corridor for ambulances.

what is your project?
SmartPath is a real-time traffic simulation system that shows how smart cities manage vehicles.
It detects accidents automatically, simulates live traffic, and creates a Green Corridor for ambulances.
The system clears the path for emergency vehicles and guides them to the destination using shortest-route logic.
Everything runs inside a simple 2D grid using Python + Streamlit.


Use Case:
A smart city control center uses sensors and AI to monitor traffic. When an accident happens, the system immediately detects it and sends an ambulance. SmartPath simulates this behavior:

Accident appears → 🔥

System generates shortest ambulance path → 🚑

Corridor lights turn green → 🟩

Traffic clears → ambulance passes smoothly

Incident is resolved and removed

This demonstrates faster emergency response, traffic management, and AI-assisted mobility.


Normal Traffic:
⬜ 🚗 ⬜ 🚗 ⬜ ⬜ ⬜

After Green Corridor:
🟩 🚗 🟩 🚗 🟩 🚑 🟩

All 🟩 cells show the cleared path for ambulance movement.
