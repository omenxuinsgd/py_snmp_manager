import asyncio
import time
from pysnmp.hlapi.v3arch.asyncio import *

class ESP32SNMPManager:
    def __init__(self, agent_ip, community='public'):
        self.agent_ip = agent_ip
        self.community = community
        self.oids = {
            'changing_number': '1.3.6.1.4.1.5.0',
            'settable_number': '1.3.6.1.4.1.5.1',
            'another_number': '1.3.6.1.4.1.4.0',
            'static_string': '1.3.6.1.4.1.5.11',
            'changeable_string': '1.3.6.1.4.1.5.12',
            'uptime': '1.3.6.1.2.1.1.3.0'
        }

    async def snmp_get(self, oid):
        """Get a single OID value from the agent."""
        try:
            errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
                SnmpEngine(),
                CommunityData(self.community),
                await UdpTransportTarget.create((self.agent_ip, 161), timeout=3.0, retries=2),
                ContextData(),
                ObjectType(ObjectIdentity(oid))
            )

            if errorIndication:
                return f"Error: {errorIndication}"
            elif errorStatus:
                return f"SNMP Error: {errorStatus.prettyPrint()}"
            else:
                for varBind in varBinds:
                    return varBind[1]
        except Exception as e:
            return f"Exception: {e}"

    async def snmp_set_int(self, oid, value):
        """Set an integer OID on the agent."""
        try:
            errorIndication, errorStatus, errorIndex, varBinds = await set_cmd(
                SnmpEngine(),
                CommunityData('private', mpModel=1),
                await UdpTransportTarget.create((self.agent_ip, 161), timeout=3.0, retries=2),
                ContextData(),
                ObjectType(ObjectIdentity(oid), Integer(value))
            )

            if errorIndication:
                return f"Set Error: {errorIndication}"
            elif errorStatus:
                return f"Set Error: {errorStatus.prettyPrint()}"
            else:
                return f"Successfully set to {value}"
        except Exception as e:
            return f"Set Exception: {e}"

    async def snmp_set_string(self, oid, value):
        """Set a string OID on the agent."""
        try:
            errorIndication, errorStatus, errorIndex, varBinds = await set_cmd(
                SnmpEngine(),
                CommunityData('private', mpModel=1),
                await UdpTransportTarget.create((self.agent_ip, 161), timeout=3.0, retries=2),
                ContextData(),
                ObjectType(ObjectIdentity(oid), OctetString(value))
            )

            if errorIndication:
                return f"Set Error: {errorIndication}"
            elif errorStatus:
                return f"Set Error: {errorStatus.prettyPrint()}"
            else:
                return f"Successfully set to '{value}'"
        except Exception as e:
            return f"Set Exception: {e}"

    async def monitor_all(self, show_header=True):
        """Monitor all OIDs defined for the ESP32."""
        if show_header:
            print(f"\n📊 Monitoring ESP32 at {self.agent_ip} - {time.strftime('%H:%M:%S')}")
            print("=" * 60)
        
        results = {}
        for name, oid in self.oids.items():
            value = await self.snmp_get(oid)
            results[name] = value
            status = "✅" if not isinstance(value, str) or "Error" not in value else "❌"
            print(f"{status} {name:20}: {value}")
        
        return results

    async def continuous_monitor(self, interval=3, duration=30):
        """Continuous monitoring for a specified duration."""
        print(f"\n🔄 Starting continuous monitoring (every {interval}s for {duration}s)")
        start_time = time.time()
        monitor_count = 0
        
        while time.time() - start_time < duration:
            monitor_count += 1
            print(f"\n📈 Monitoring Cycle #{monitor_count}")
            await self.monitor_all(show_header=False)
            await asyncio.sleep(interval)
        
        print(f"\n✅ Completed {monitor_count} monitoring cycles")

    async def test_trap_scenarios(self):
        """Test different scenarios that trigger traps."""
        print("\n🎯 Testing SNMP Trap Scenarios")
        print("=" * 50)
        
        # Test 1: Set even number (should trigger INFORM trap)
        print("\n1. Testing EVEN number (42) - Should trigger INFORM trap:")
        result = await self.snmp_set_int(self.oids['settable_number'], 42)
        print(f"   Result: {result}")
        await asyncio.sleep(2)
        
        # Verify the change
        current_value = await self.snmp_get(self.oids['settable_number'])
        print(f"   Current value: {current_value}")
        
        # Test 2: Set odd number (should trigger regular trap)
        print("\n2. Testing ODD number (77) - Should trigger regular trap:")
        result = await self.snmp_set_int(self.oids['settable_number'], 77)
        print(f"   Result: {result}")
        await asyncio.sleep(2)
        
        # Verify the change
        current_value = await self.snmp_get(self.oids['settable_number'])
        print(f"   Current value: {current_value}")
        
        # Test 3: Change the string value
        print("\n3. Testing string change:")
        new_string = f"Updated at {time.strftime('%H:%M:%S')}"
        result = await self.snmp_set_string(self.oids['changeable_string'], new_string)
        print(f"   Result: {result}")
        
        # Verify the change
        current_string = await self.snmp_get(self.oids['changeable_string'])
        print(f"   Current string: {current_string}")

async def interactive_menu():
    """Interactive menu for SNMP operations."""
    manager = ESP32SNMPManager("10.231.123.231")
    
    while True:
        print("\n" + "="*50)
        print("🚀 ESP32 SNMP Manager - Interactive Menu")
        print("="*50)
        print("1. 📊 Single Monitoring Cycle")
        print("2. 🔄 Continuous Monitoring (30 seconds)")
        print("3. 🎯 Test Trap Scenarios")
        print("4. ✏️  Manual SET Operation")
        print("5. 📈 Monitor Specific OID")
        print("6. 🚪 Exit")
        print("-"*50)
        
        choice = input("Select option (1-6): ").strip()
        
        if choice == '1':
            await manager.monitor_all()
            input("\nPress Enter to continue...")
            
        elif choice == '2':
            await manager.continuous_monitor(interval=3, duration=30)
            
        elif choice == '3':
            await manager.test_trap_scenarios()
            input("\nPress Enter to continue...")
            
        elif choice == '4':
            print("\nManual SET Operation")
            print("Available OIDs:")
            for name, oid in manager.oids.items():
                print(f"  {name:20}: {oid}")
            
            oid_name = input("Enter OID name: ").strip()
            if oid_name in manager.oids:
                oid = manager.oids[oid_name]
                value_type = input("Value type (int/str): ").strip().lower()
                value = input("Value: ").strip()
                
                if value_type == 'int':
                    result = await manager.snmp_set_int(oid, int(value))
                else:
                    result = await manager.snmp_set_string(oid, value)
                print(f"Result: {result}")
                
                # Show updated value
                current = await manager.snmp_get(oid)
                print(f"Current value: {current}")
            else:
                print("❌ Invalid OID name")
            input("\nPress Enter to continue...")
            
        elif choice == '5':
            print("\nMonitor Specific OID")
            for name, oid in manager.oids.items():
                print(f"  {name:20}: {oid}")
            
            oid_name = input("Enter OID name: ").strip()
            if oid_name in manager.oids:
                value = await manager.snmp_get(manager.oids[oid_name])
                print(f"📋 {oid_name}: {value}")
            else:
                print("❌ Invalid OID name")
            input("\nPress Enter to continue...")
            
        elif choice == '6':
            print("👋 Exiting...")
            break
            
        else:
            print("❌ Invalid choice, please try again")

# Simple monitoring version
async def simple_monitor():
    """Simple continuous monitoring version."""
    manager = ESP32SNMPManager("10.231.123.231")
    
    print("🚀 Starting ESP32 SNMP Simple Monitor")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            await manager.monitor_all()
            print("\n" + "="*60)
            print("Next update in 5 seconds...")
            await asyncio.sleep(5)
    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")

if __name__ == "__main__":
    # Choose which version to run:
    
    # Option 1: Interactive Menu (uncomment to use)
    asyncio.run(interactive_menu())
    
    # Option 2: Simple Continuous Monitor (uncomment to use)
    # asyncio.run(simple_monitor())