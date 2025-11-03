import asyncio
from pysnmp.hlapi.v3arch.asyncio import *

async def get_snmp_value(ip, oid):
    errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
        SnmpEngine(),
        CommunityData('public'),
        await UdpTransportTarget.create((ip, 161)),
        ContextData(),
        ObjectType(ObjectIdentity(oid))
    )

    if errorIndication:
        print(f"Error: {errorIndication}")
    elif errorStatus:
        print(f"SNMP Error: {errorStatus.prettyPrint()}")
    else:
        for varBind in varBinds:
            print(f"Success: {varBind[0]} = {varBind[1]}")

# Run the async function
asyncio.run(get_snmp_value("10.231.123.231", "1.3.6.1.4.1.5.0"))