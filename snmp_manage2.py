import asyncio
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
        }

    async def snmp_get(self, oid):
        """Get a single OID value from the agent."""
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
                return varBind[1]  # Return the value part

    async def snmp_set_int(self, oid, value):
        """Set an integer OID on the agent. Uses the 'private' community for write access."""
        errorIndication, errorStatus, errorIndex, varBinds = await set_cmd(
            SnmpEngine(),
            CommunityData('private', mpModel=1),  # Use write community
            await UdpTransportTarget.create((self.agent_ip, 161), timeout=3.0, retries=2),
            ContextData(),
            ObjectType(ObjectIdentity(oid), Integer(value))
        )

        if errorIndication:
            print(f"Set Error: {errorIndication}")
            return False
        elif errorStatus:
            print(f"Set Error: {errorStatus.prettyPrint()}")
            return False
        else:
            print(f"Successfully set {oid} to {value}")
            return True

    async def monitor_all(self):
        """Monitor all OIDs defined for the ESP32."""
        print(f"Monitoring ESP32 at {self.agent_ip}...")
        for name, oid in self.oids.items():
            value = await self.snmp_get(oid)
            print(f"{name:20}: {value}")

async def main():
    manager = ESP32SNMPManager("10.231.123.231")  # Use your ESP32's IP

    # Monitor initial values
    await manager.monitor_all()

    # Example: Set the 'settable_number' to trigger a trap
    print("\n--- Testing SET operation ---")
    await manager.snmp_set_int(manager.oids['settable_number'], 42)

    # Monitor again to see the change
    print("\n--- Monitoring after SET ---")
    await manager.monitor_all()

# Run the main async function
asyncio.run(main())