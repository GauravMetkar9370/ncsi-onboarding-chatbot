# NCS Group - Laptop Setup FAQ

## Where do I collect my laptop on Day 1?
Your laptop is prepared before your joining date by the IT team.
Singapore (NCS Hub): Collect from IT Asset Desk, Level 1, NCS Hub,
5 Ang Mo Kio Street 62, Singapore 569141.
India (NCSI Pune): Collect from IT Support Desk, 5th Floor,
IT-07 Building, Blue Ridge Township, Hinjewadi, Pune 411057.
Carry your offer letter and government photo ID.
Sign the IT Asset Acknowledgement Form before leaving the IT desk.
Your laptop will be pre-configured with your NCS email and standard software.

## What laptop will I receive at NCS?
Laptops are assigned based on your role and project requirements.
Standard models used at NCS:
Software Engineer: Dell Latitude 5540 or MacBook Pro 14 inch M3
Senior Engineer or Tech Lead: Dell Precision 5570 or MacBook Pro 16 inch M3 Pro
Data Engineer or Analyst: Dell Precision 5570 or MacBook Pro 14 inch M2 Pro
Designer or UX: MacBook Pro 16 inch M3
Manager or Partner: Dell Latitude 7440 or MacBook Air 15 inch M2
Support and Operations: Dell Latitude 5440 or Dell Inspiron 15
All laptops come with a charger, USB-C hub and laptop bag.
MacBooks come with USB-C to HDMI adapter.

## What are the NCS password requirements?
Minimum 14 characters (NCS follows Microsoft Entra ID policy)
Must include: uppercase letter, lowercase letter, number and special character
Cannot reuse last 10 passwords
Password does not expire if MFA is enabled (Microsoft best practice)
If MFA is not set up, password expires every 90 days
Reset via Microsoft Self Service Password Reset (SSPR):
https://aka.ms/sspr
Or contact IT via ServiceNow.

## What WiFi should I connect to in the NCS office?
Singapore NCS Hub: connect to NCS-Corp or Singtel-Staff
India NCSI Pune Hinjewadi: connect to NCSI-Corporate
Authentication: WPA2-Enterprise using your NCS Microsoft 365 credentials
Format: firstname.lastname@ncs.com.sg (Singapore)
Format: firstname.lastname@ncsi.com (India)
Guest WiFi is available for visitors: NCSI-Guest (no company access)
Do not connect to personal hotspots for company work without VPN.

## What mandatory software must I install on my NCS laptop?
The following software is pushed automatically via Microsoft Intune MDM
within 2 hours of laptop activation:
1. Microsoft 365 (Outlook, Teams, Word, Excel, PowerPoint, OneNote)
2. Microsoft Authenticator (for MFA)
3. Cisco AnyConnect (VPN client)
4. Endpoint security agent (managed by IT, auto-installed)
5. Zscaler Client Connector (web filtering and DLP)
6. Microsoft OneDrive (file sync)
Additional software installed manually by employee:
7. Google Chrome (download from https://www.google.com/chrome)
8. VS Code (https://code.visualstudio.com) for developers
9. IntelliJ IDEA (request licence via ServiceNow) for Java developers
10. Git (https://git-scm.com/downloads)
11. Docker Desktop (request approval via ServiceNow)
All other software must be approved via ServiceNow before installation.

## How do I set up Microsoft Authenticator for MFA?
MFA is mandatory for all NCS employees.
1. Download Microsoft Authenticator on your mobile
   (App Store or Google Play Store)
2. Open the app and tap Add Account
3. Select Work or School account
4. On your laptop open: https://aka.ms/mfasetup
5. Sign in with your NCS email
6. Scan the QR code shown on screen using the Authenticator app
7. Enter the 6-digit code to verify
8. MFA setup is complete
If you lose your phone contact IT via ServiceNow immediately to reset MFA.

## How do I set up Cisco AnyConnect VPN?
Cisco AnyConnect is pre-installed on your NCS laptop via MDM.
To connect:
1. Open Cisco AnyConnect from your applications
2. Enter VPN server: vpn.ncs.com.sg (Singapore) or vpn.ncsi.com (India)
3. Click Connect
4. Enter your NCS email and password
5. Approve the MFA push notification on your Microsoft Authenticator app
6. VPN connected successfully
Always connect VPN when working from home or any location outside the office.
Disconnect VPN when not needed to save bandwidth.

## How do I configure Git on my NCS laptop?
Open Terminal (Mac or Linux) or Command Prompt (Windows) and run:
git config --global user.name "Your Full Name"
git config --global user.email "firstname.lastname@ncsi.com"
git config --global core.editor "code --wait"
git config --global init.defaultBranch main
Generate SSH key for GitHub or GitLab access:
ssh-keygen -t ed25519 -C "firstname.lastname@ncsi.com"
Copy the public key and add it to your GitHub or GitLab profile under SSH Keys.
Request repository access via ServiceNow after SSH key is added.

## How do I enable disk encryption on my NCS laptop?
Disk encryption is mandatory for all NCS laptops.
Windows: BitLocker is enabled automatically via Microsoft Intune.
You will see a prompt to save the BitLocker recovery key on first login.
Save the key to your Microsoft Entra ID account when prompted.
Mac: FileVault is required.
1. Go to System Settings > Privacy and Security > FileVault
2. Click Turn On FileVault
3. Select Allow my iCloud account to unlock my disk
4. Click Continue and restart when prompted
Contact IT via ServiceNow if encryption is not activated within 24 hours.

## How do I set up Microsoft Outlook email on my laptop?
Microsoft Outlook is pre-installed via Microsoft 365.
On first launch Outlook auto-detects your NCS account.
Sign in with: firstname.lastname@ncs.com.sg (Singapore)
or: firstname.lastname@ncsi.com (India)
Complete MFA verification on your Authenticator app.
Your calendar, contacts and mailbox sync automatically.
Email signature template is available on the NCS SharePoint intranet.
Download and add your signature on Day 1.

## How do I access Microsoft Teams?
Microsoft Teams is your primary communication tool at NCS.
It is pre-installed on your laptop via Microsoft 365.
Sign in with your NCS Microsoft 365 credentials.
Teams you will be added to automatically on Day 1:
- Your department or business unit team
- Your project team (added by project lead)
- All-NCS announcements channel
- NCSI India general channel
Set your profile photo and job title in Teams on Day 1.
Your Teams status syncs with your Outlook calendar automatically.

## How do I connect to a monitor or external display?
All NCS offices have docking stations or HDMI ports at workstations.
MacBook: use the included USB-C to HDMI adapter or connect to dock.
Dell Latitude and Precision: connect via USB-C dock or HDMI directly.
If a docking station is not available at your desk raise a request
via ServiceNow under Hardware Request.
Singapore NCS Hub has hot-desking areas with monitors available on a
first come first served basis.

## What should I do if my laptop is lost or stolen?
Report immediately to:
1. Your direct manager (same day)
2. IT Security via ServiceNow (P1 Critical ticket)
3. Singapore: IT Helpdesk +65 6556 8000
4. India: IT floor support or raise P1 via ServiceNow
IT will remotely wipe the device using Microsoft Intune within 2 hours.
Do not delay reporting as company and client data may be at risk.
A police report may be required for insurance purposes.

## How do I reset my NCS laptop password?
Use Microsoft Self Service Password Reset (SSPR):
URL: https://aka.ms/sspr
Enter your NCS email address and verify via Authenticator app.
Set a new password following NCS password policy.
If SSPR is not set up contact IT:
Singapore: raise P2 ticket in ServiceNow or call +65 6556 8000
India: raise P2 ticket in ServiceNow

## What are the IT ticket priority levels at NCS?
P1 Critical: 1 hour response. Examples: laptop not booting,
account locked out, data breach suspected, laptop lost or stolen.
P2 High: 4 hours response. Examples: cannot access email or Teams,
VPN not connecting, software not working for project delivery.
P3 Medium: 1 business day. Examples: software installation request,
peripheral setup, general configuration help.
P4 Low: 3 business days. Examples: cosmetic issues, feature requests,
general IT queries not affecting work.

## What is the NCS Acceptable Use Policy for laptops?
NCS laptops are for business use only.
Do not install unlicensed or personal software.
Do not store company or client data on personal devices or personal cloud.
All internet traffic on company laptops is monitored via Zscaler.
Blocked categories: personal social media, streaming, gambling, hacking tools.
Do not share your laptop login credentials with anyone.
Lock your screen when stepping away from your desk (Windows+L or Cmd+Ctrl+Q).
Report any suspicious activity to security@ncs.com.sg immediately.

## Contact for laptop and IT support
Singapore IT Helpdesk: +65 6556 8000 (ask for IT Support)
India NCSI IT Support: raise ticket via ServiceNow
ServiceNow Portal: login with your NCS Microsoft 365 SSO
Email: itsupport@ncs.com.sg
IT Support Hours Singapore: Monday to Friday 8AM to 8PM SGT
IT Support Hours India: Monday to Friday 8AM to 8PM IST
For emergencies outside hours: raise P1 ticket in ServiceNow
On-call IT team responds to P1 tickets 24 by 7.