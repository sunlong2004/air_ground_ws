uint8 UNKNOWN=0
uint8 READY=1
uint8 TRANSPORT=2
uint8 TAKEOFF=3
uint8 INSPECT=4
uint8 RENDEZVOUS=5
uint8 TRACK=6
uint8 LANDING=7
uint8 COMPLETE=8
uint8 ABORT=9

std_msgs/Header header
uint8 state
string description
