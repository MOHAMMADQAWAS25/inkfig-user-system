# InkFig Brevo fixed egress

## 2026-12-02 checkpoint

The owner approved paid fixed egress. AWS stack `inkfig-brevo-egress` in `eu-west-1` is `CREATE_COMPLETE`. Its reserved public IPv4 is `52.215.122.212`. The NAT gateway is disabled. The production user API remains on its original networking and health passed. Account-side allowlisting is pending. The browser tool cannot access the signed-in Brevo dashboard in this session.

After the Brevo owner confirms authorization, enable `EnableNatGateway` and wait for the stack update and subnet exports. Update the live user SAM stack with the reviewed VPC change and set `BrevoEgressStackName=inkfig-brevo-egress`, retaining all existing parameter values. Verify the generated Lambda role includes VPC access, keep the other user Lambda functions outside the new VPC, then confirm the API health, a database-backed read, the active sender and template from the fixed egress path, and actual email delivery if an approved test inbox is available.

The cutover is reversible by setting `BrevoEgressStackName` back to an empty string. The network stack is separate. To stop NAT charges after rollback, detach the app first and then disable NAT. The reserved IPv4 has its own AWS charge while it remains allocated.

## 2026-12-02 production cutover

Brevo authorized 52.215.122.212 and API blocking remained on. The network stack enabled NAT and the user stack activated the fixed-egress parameter. Live API health and database-backed login smoke checks passed. A temporary probe from the production network verified the fixed address, active Brevo template, and HTTP 201 responses for the signup and reset sandbox requests. The probe was removed and sent no messages.
