"""Pieces shared by the Netmiko lessons."""

LEAF1 = '''leaf1 = {
    "device_type": "arista_eos",
    "host": "10.0.0.11",
    "username": "netops",
    "password": "lab123",
}
'''
SETUP = "from netmiko import ConnectHandler\n\n" + LEAF1

# A helper most later lessons use, so the questions can stay about one thing.
LOGIN = '''def login(host):
    return ConnectHandler(
        device_type="arista_eos", host=host,
        username="netops", password="lab123",
    )
'''

HANDLER = "<code>ConnectHandler(**leaf1)</code> logs in over SSH. The <code>**</code> hands it everything in the dict as settings."
SEND = "<code>conn.send_command(\"show ...\")</code> runs one show command and gives back its output as one piece of text."
WITH = "<code>with ConnectHandler(...) as conn:</code> logs out for you when the indented part ends."
LOGIN_RULE = "<code>login(host)</code> logs in to a device and gives you the connection."

# What the learner sees instead of the login() helper itself. Kept narrow so nothing is cut off on a phone.
LOGIN_HELP = "login(host)\n# logs in to a device and\n# returns the connection"
