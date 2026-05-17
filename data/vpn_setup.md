# NCS Group - VPN Setup FAQ

## What VPN software does NCS use?
NCS uses Cisco AnyConnect Secure Mobility Client for remote access VPN.
This is the standard VPN client used across all NCS offices globally
including Singapore (NCS Hub) and India (NCSI Pune, Hinjewadi).
Cisco AnyConnect is pre-installed on your NCS laptop via Microsoft Intune MDM
within 2 hours of laptop activation on Day 1.
You do not need to download it manually if your laptop was provisioned by IT.

## When do I need to use VPN?
You must connect to VPN whenever you are working from:
- Home or any remote location outside the NCS office
- A client site that is not on the NCS network
- A public WiFi network (cafe, airport, hotel)
- A personal mobile hotspot
You do NOT need VPN when working from:
- NCS Hub, Singapore (5 Ang Mo Kio Street 62)
- NCSI Pune office (IT-07 Building, Blue Ridge Township, Hinjewadi)
- Any other official NCS office location connected to NCS-Corporate WiFi
Always connect VPN before accessing any NCS internal systems, GitHub
repositories, Jira, Confluence, or cloud platforms from outside the office.

## How do I request VPN access?
VPN access is provisioned automatically for permanent NCS employees.
If your VPN is not working or was not set up on Day 1:
1. Log in to ServiceNow using your NCS Microsoft 365 credentials
2. Navigate to Access Requests and select New Request
3. Search for Cisco AnyConnect VPN Access
4. Fill in your employee ID, department, reporting manager name and reason
5. Your manager receives an approval request via email and Microsoft Teams
6. IT provisions your VPN account within 1 business day of manager approval
7. You receive an email confirmation with your VPN server address and setup steps
Contractors and vendors: contact your NCS project manager to raise
a VPN access request on your behalf.

## How do I install Cisco AnyConnect on Windows?
If Cisco AnyConnect was not pushed automatically via Intune:
1. Raise a ServiceNow software request for Cisco AnyConnect
2. IT will push the installer via Intune (no manual download needed)
If you need to install manually on a personal device:
1. Contact IT via ServiceNow to request the AnyConnect download link
   (NCS does not provide direct public download links for security reasons)
2. Run the installer as Administrator on Windows
3. Follow the installation wizard
4. Accept the License Agreement and click Finish
5. Restart your computer after installation

## How do I install Cisco AnyConnect on macOS?
If Cisco AnyConnect was not pushed via Intune on your NCS Mac:
1. Raise a ServiceNow software request for Cisco AnyConnect macOS
2. IT pushes the installer via Intune
If installing manually on a personal Mac:
1. Contact IT via ServiceNow for the download link
2. Open the downloaded PKG file
3. Follow the installation prompts
4. Go to System Settings > Privacy and Security
5. Under Security, click Allow for Cisco AnyConnect extensions
6. Restart your Mac after installation

## How do I install Cisco AnyConnect on Linux?
Linux is supported for NCS developers using personal or project Linux machines.
Contact IT via ServiceNow for the Linux AnyConnect package.
Typical installation for Ubuntu or Debian based systems:
sudo apt-get update
sudo apt-get install -y libpangox-1.0-0 libpangoxft-1.0-0
chmod +x anyconnect-linux64-*.sh
sudo ./anyconnect-linux64-*.sh
Verify installation: /opt/cisco/anyconnect/bin/vpn --version

## What is the NCS VPN server address?
Singapore employees and global NCS staff:
VPN server: vpn.ncs.com.sg
India NCSI employees (Pune):
VPN server: vpn.ncsi.com
If you are unsure which server to use contact IT via ServiceNow.
Do not share VPN server addresses outside of NCS.

## How do I connect to VPN step by step?
1. Open Cisco AnyConnect from your applications or system tray
2. In the server address field enter your VPN server:
   Singapore: vpn.ncs.com.sg
   India: vpn.ncsi.com
3. Click Connect
4. Enter your NCS email address as your username:
   Singapore: firstname.lastname@ncs.com.sg
   India: firstname.lastname@ncsi.com
5. Enter your NCS Microsoft 365 password
6. A Microsoft Authenticator push notification appears on your phone
7. Open the Microsoft Authenticator app and tap Approve
8. Alternatively enter the 6-digit code shown in the Authenticator app
9. VPN connects successfully
Note: MFA approval must be completed within 60 seconds of the prompt.

## How do I set up Microsoft Authenticator for VPN MFA?
MFA is mandatory for all NCS VPN connections.
Setup steps:
1. Download Microsoft Authenticator on your mobile phone
   iOS: App Store, search Microsoft Authenticator
   Android: Google Play Store, search Microsoft Authenticator
2. Open the app and tap the plus icon to Add Account
3. Select Work or School account
4. On your NCS laptop open: https://aka.ms/mfasetup
5. Sign in with your NCS Microsoft 365 credentials
6. Select Add sign-in method and choose Authenticator app
7. Scan the QR code displayed on your laptop screen using the app
8. Enter the 6-digit verification code shown in the app to confirm
9. MFA setup is complete
If you lose your phone or cannot access Authenticator contact IT
immediately via ServiceNow to reset your MFA.
Singapore IT: +65 6556 8000

## How do I verify my VPN connection is working?
After connecting, verify:
1. Cisco AnyConnect icon in the system tray or menu bar shows a lock icon
2. AnyConnect status shows: Connected to vpn.ncs.com.sg (Singapore)
   or Connected to vpn.ncsi.com (India)
3. Open a browser and try accessing an internal NCS resource
4. Your device IP address changes to an NCS internal IP range
Test connectivity on Windows Command Prompt:
nslookup portal.ncs.com.sg
On Mac or Linux Terminal:
curl -I https://portal.ncs.com.sg

## How do I disconnect from VPN?
1. Click the Cisco AnyConnect icon in the system tray (Windows)
   or menu bar (Mac)
2. Click Disconnect
3. VPN session ends securely
Always disconnect VPN when you finish working remotely.
VPN sessions that are idle for more than 4 hours are automatically
disconnected by NCS security policy to protect the network.

## What VPN access levels are available at NCS?
NCS VPN access is role-based and assigned automatically based on your
employment type and project requirements:

Standard Employee Access:
Covers Microsoft 365, internal NCS portals, ServiceNow, Jira,
Confluence, GitHub Enterprise, Darwinbox (India), and SharePoint.

Developer Access:
Includes standard access plus development environment servers,
development databases (read only) and CI/CD pipeline tools.

Infrastructure and DevOps Access:
Includes developer access plus staging environment servers,
Kubernetes dashboards and Azure Monitor. Requires Cybersecurity approval.

Contractor or Vendor Access:
Limited to specific project resources only.
Approved by NCS project manager and Cybersecurity team.
Access is time-limited and reviewed monthly.

To request a change in your VPN access level raise a ServiceNow
access modification request with your manager's approval.

## What is NCS split tunneling policy?
NCS uses split tunneling on the VPN.
NCS internal traffic (SharePoint, GitHub, Jira, internal servers) routes
through the VPN tunnel.
General internet traffic (browsing, streaming, personal apps) routes
through your local ISP directly.
This reduces load on the NCS network while keeping corporate data secure.
Note: All traffic on NCS corporate devices is also filtered by Zscaler
regardless of VPN connection status, in line with NCS's Data Protection
Trustmark (DPTM) certification requirements.

## I cannot connect to the VPN server. What should I do?
Step 1: Check your internet connection is working
(try loading any public website like https://www.ncs.co)
Step 2: Verify you are using the correct VPN server address
Singapore: vpn.ncs.com.sg
India: vpn.ncsi.com
Step 3: Ensure your NCS Microsoft 365 password is not expired
Reset via: https://aka.ms/sspr
Step 4: Check your ServiceNow VPN access ticket status
Step 5: Restart Cisco AnyConnect and try again
Step 6: Restart your computer and try again
Step 7: If still failing raise a P2 ServiceNow ticket or contact IT:
Singapore: +65 6556 8000
India: Raise via ServiceNow or contact IT desk at Hinjewadi office

## MFA is not working. What should I do?
1. Ensure your phone date and time are set to Automatic
   (incorrect time causes OTP codes to be invalid)
2. Close and reopen the Microsoft Authenticator app
3. Try entering the 6-digit code manually instead of push notification
4. Re-register MFA at: https://aka.ms/mfasetup
5. If you cannot access MFA setup, call IT immediately:
   Singapore: +65 6556 8000
   India: Raise P1 ServiceNow ticket

## VPN connects but I cannot access internal tools. What should I do?
1. Disconnect VPN and reconnect
2. Flush DNS cache:
   Windows: Open Command Prompt as Admin and run ipconfig /flushdns
   Mac: sudo dscacheutil -flushcache && sudo killall -HUP mDNSResponder
   Linux: sudo systemd-resolve --flush-caches
3. Clear browser cache and cookies then retry
4. Try accessing the tool from a different browser
5. Check if the tool you are accessing requires a specific VPN access level
   (raise ServiceNow request if you need elevated access)
6. Raise a P2 ServiceNow ticket if the issue persists

## VPN keeps disconnecting. What should I do?
1. Check your home internet stability
   (VPN drops if your internet connection is unstable)
2. Connect your laptop to a wired ethernet connection instead of WiFi
   if possible for a more stable connection
3. Disable battery or power saver mode on your laptop
   (power saving can suspend the network adapter causing VPN drops)
4. Update Cisco AnyConnect to the latest version via ServiceNow request
5. Check if your ISP is throttling VPN traffic
   (some ISPs in India throttle UDP traffic used by VPN)
6. Try switching to a wired connection or a different WiFi network
7. Raise a P3 ServiceNow ticket if issue persists regularly

## Is my VPN connection monitored by NCS?
Yes. NCS monitors all VPN connections and network activity in line
with its Data Protection Trustmark (DPTM) certification from IMDA Singapore.
NCS also uses Zscaler for web filtering and Data Loss Prevention (DLP)
on all corporate devices.
Usage monitoring is for security purposes only and governed by the
NCS Acceptable Use Policy which you acknowledged during onboarding.
Do not use the NCS VPN for personal activities or to bypass content filters.

## Contact for VPN and remote access issues

Singapore (NCS Hub):
IT Helpdesk Phone: +65 6556 8000 (press option for IT Support)
Email: itsupport@ncs.com.sg
ServiceNow: login with NCS Microsoft 365 SSO
IT Support Hours: Monday to Friday 8AM to 8PM SGT
After hours P1 support: raise P1 in ServiceNow for on-call response

India (NCSI Pune Hinjewadi):
IT Support Desk: 5th Floor, IT-07 Building, Blue Ridge Township,
Hinjewadi Phase 1, Pune 411057
Email: itsupport@ncs.com.sg
ServiceNow: login with NCS Microsoft 365 SSO
IT Support Hours: Monday to Friday 8AM to 8PM IST
After hours P1 support: raise P1 in ServiceNow

NCS official website: https://www.ncs.co
Always verify NCS communications come from @ncs.com.sg email addresses.
Report suspicious emails or phishing attempts to: security@ncs.com.sg