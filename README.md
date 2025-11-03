# 🚀 ESP32 SNMP Manager (Async Python)

A modern **asynchronous SNMP manager** built with Python and `pysnmp.hlapi.v3arch.asyncio`, designed to interact with **ESP32-based SNMP agents**. This tool allows you to monitor OIDs, send SET commands, and test SNMP traps with ease — all through a friendly interactive CLI.

---

## ✨ Features

* 🧠 **Asynchronous SNMP operations** (no blocking calls)
* 📊 **Monitor multiple OIDs** in real-time
* 🔄 **Continuous monitoring mode** with interval control
* 🎯 **Trap scenario testing** for even/odd number triggers and string changes
* ✏️ **Manual SNMP SET** (supports integer and string values)
* 💬 **Interactive CLI menu** for easy operation
* 🧩 **Simple mode** for headless continuous monitoring

---

## 🧰 Requirements

Ensure you have Python 3.8+ and install dependencies:

```bash
pip install pysnmp asyncio
```

> 💡 `pysnmp` must support the `v3arch.asyncio` architecture (included in recent versions).

---

## ⚙️ Configuration

Set your target **ESP32 SNMP Agent IP** in the script:

```python
manager = ESP32SNMPManager("10.231.123.231")
```

You can customize OIDs inside the class:

```python
self.oids = {
    'changing_number': '1.3.6.1.4.1.5.0',
    'settable_number': '1.3.6.1.4.1.5.1',
    'another_number': '1.3.6.1.4.1.4.0',
    'static_string': '1.3.6.1.4.1.5.11',
    'changeable_string': '1.3.6.1.4.1.5.12',
    'uptime': '1.3.6.1.2.1.1.3.0'
}
```

---

## 🖥️ Usage

### 1️⃣ Interactive Mode

Run the interactive CLI where you can monitor, test traps, and send SET requests:

```bash
python esp32_snmp_manager.py
```

Example menu:

```
🚀 ESP32 SNMP Manager - Interactive Menu
1. 📊 Single Monitoring Cycle
2. 🔄 Continuous Monitoring (30 seconds)
3. 🎯 Test Trap Scenarios
4. ✏️  Manual SET Operation
5. 📈 Monitor Specific OID
6. 🚪 Exit
```

### 2️⃣ Simple Monitoring Mode

If you want continuous logging only (for dashboards or terminals):

```python
# Uncomment this line in main section:
# asyncio.run(simple_monitor())
```

This will run an infinite monitoring loop until you stop it with `Ctrl + C`.

---

## 🧪 Trap Testing

The `test_trap_scenarios()` method simulates several SNMP operations that can trigger traps on your ESP32 agent:

| Test          | Description                 | Expected Trap      |
| ------------- | --------------------------- | ------------------ |
| Even number   | `settable_number = 42`      | INFORM Trap        |
| Odd number    | `settable_number = 77`      | Regular Trap       |
| String change | Updates `changeable_string` | Custom String Trap |

---

## 🧩 Code Structure

```
📁 esp32-snmp-manager
│
├── esp32_snmp_manager.py   # Main script (this repository)
├── README.md               # Documentation
└── requirements.txt        # Optional dependency file
```

---

## 🧠 Example Output

```bash
📊 Monitoring ESP32 at 10.231.123.231 - 15:20:02
============================================================
✅ changing_number      : 102
✅ settable_number      : 77
✅ another_number       : 55
✅ static_string        : ESP32-SNMP-Agent
✅ changeable_string    : Updated at 15:19:58
✅ uptime               : 305000
```

---

## 🧰 Troubleshooting

| Issue                      | Possible Cause              | Fix                                  |
| -------------------------- | --------------------------- | ------------------------------------ |
| `Error: RequestTimedOut()` | Wrong IP / SNMP not running | Check ESP32 SNMP agent and IP        |
| `Set Error: noAccess`      | Using wrong community       | Use `private` for write access       |
| Slow response              | Network latency             | Increase timeout or reduce OID count |

---

## 💡 Future Improvements

* 🕹️ Web-based dashboard with real-time SNMP data
* 📈 Historical data logging
* ⚠️ Trap listener integration
* 🔐 SNMPv3 support

---

## 📜 License

MIT License © 2025 — Developed for ESP32 SNMP demo & learning purposes.

---

### ❤️ Contributions

Pull requests, ideas, and improvements are always welcome! Feel free to fork and enhance this project.

**Let's make ESP32 + SNMP smarter together! 💪**
