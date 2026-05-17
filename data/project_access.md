# NCS Group - Project Access FAQ

## How does project access work at NCS?
All system and project access at NCS is managed through ServiceNow,
NCS's official IT Service Management platform.
NCS is a verified ServiceNow channel partner and uses it for all
IT requests, access provisioning and incident management.
Access follows the Principle of Least Privilege — you receive only
the access needed for your specific role and project.
All access requests require manager approval before provisioning.

---

## HOW TO REQUEST ACCESS

## How do I request access to any system or tool?
1. Log in to ServiceNow using your NCS Microsoft 365 SSO credentials
2. Navigate to Access Requests and select New Request
3. Search for the system or tool you need (Jira, GitHub, Azure, GCP etc.)
4. Fill in your employee ID, project name, business justification
5. Your reporting manager receives an approval notification via email and Teams
6. Once approved by manager, IT provisions access within 1 business day
7. You receive a confirmation email with login instructions

## How long does access provisioning take?
Standard access: 1 business day after manager approval.
Cloud platform access (Azure, GCP, AWS): 2 to 3 business days due to
additional security review by the NCS Cybersecurity team.
Emergency access (P1): Contact IT immediately via ServiceNow P1 ticket
or call the Singapore IT Helpdesk at +65 6556 8000.
Emergency access can be granted within 2 to 4 hours with verbal manager
approval and documented justification.

---

## CODE REPOSITORIES

## What source code repository does NCS use?
NCS uses GitHub Enterprise for source code management across most projects.
This is confirmed by NCS's expanded collaboration with Microsoft in 2024.
Some legacy projects and client-specific engagements may use GitLab or
Azure DevOps repositories depending on client requirements.
Your project lead will confirm which repository your team uses on Day 1.

## How do I get access to GitHub Enterprise at NCS?
1. Raise a ServiceNow access request: Access Request > GitHub Repository Access
2. Provide your project name and repository name (ask your project lead)
3. Manager approves within 1 business day
4. You receive a GitHub invitation to your NCS email (firstname.lastname@ncs.com.sg
   for Singapore, firstname.lastname@ncsi.com for India)
5. Accept the invitation and set up 2FA (mandatory for all NCS GitHub accounts)

## How do I set up SSH key for GitHub access?
Open Terminal (Mac or Linux) or Git Bash (Windows) and run:
ssh-keygen -t ed25519 -C "firstname.lastname@ncs.com.sg"
Press Enter to accept the default file location.
Set a strong passphrase when prompted.
Copy your public key:
Mac or Linux: cat ~/.ssh/id_ed25519.pub
Windows: type %USERPROFILE%\.ssh\id_ed25519.pub
Add the key to GitHub:
Go to github.com > Settings > SSH and GPG Keys > New SSH Key
Paste your public key and save.
Test connection: ssh -T git@github.com

## What is the NCS branching strategy?
NCS follows GitFlow branching strategy across delivery projects:
main: production-ready code only. Protected branch.
develop: integration branch for ongoing development.
feature/ticket-number-description: for individual feature development.
release/version-number: for release preparation and testing.
hotfix/description: for urgent production bug fixes only.
Branch naming examples:
feature/NCS-1042-user-authentication
hotfix/NCS-2109-payment-gateway-fix
release/2.4.0

## What are the pull request and code review rules?
All code must go through a Pull Request (PR) before merging.
Minimum 1 reviewer for feature branches merging to develop.
Minimum 2 reviewers for any merge to main or release branch.
All CI/CD pipeline checks must pass before merge is allowed.
Code coverage must meet the project minimum (typically 70 to 80 percent).
PRs must reference the Jira ticket number in the PR title.
Example PR title: NCS-1042 Add OAuth2 authentication for user login

---

## PROJECT MANAGEMENT TOOLS

## How do I get Jira access?
1. Raise ServiceNow request: Access Request > Jira Project Access
2. Specify the Jira project key (ask your project lead for the exact key)
3. Common NCS Jira project key format examples:
   NCS-PROJ, NCS-GOV, NCS-ENT, NCS-INFRA
4. Manager approves and IT adds you to the project board
5. Login via your NCS Microsoft 365 SSO at https://ncs.atlassian.net
   or your company's internal Jira instance

## What is the standard Jira workflow at NCS?
NCS delivery teams follow an Agile workflow in Jira:
Backlog > To Do > In Progress > Code Review > QA and Testing > Done
Sprint ceremonies:
Sprint Planning: every 2 weeks, typically Monday morning
Daily Standup: 10:00 AM in your project time zone via Microsoft Teams
Sprint Review and Demo: end of sprint Friday afternoon
Retrospective: immediately after sprint review
Sprints run for 2 weeks. Your project lead sets the sprint schedule.

## How do I get Confluence access?
Confluence is used for all technical documentation, runbooks,
architecture decision records (ADRs) and project wikis at NCS.
1. Raise ServiceNow request: Access Request > Confluence Space Access
2. Specify the Confluence space name (ask your project lead)
3. Login via NCS Microsoft 365 SSO
All NCS projects have a dedicated Confluence space.
Your buddy will share the space link on Day 1.

---

## CLOUD PLATFORM ACCESS

## What cloud platforms does NCS work with?
NCS has strategic partnerships with all three major cloud providers:

Microsoft Azure: Primary cloud platform. NCS announced expanded collaboration
with Microsoft in January 2024 to accelerate AI and cloud innovation.
NCS created a dedicated Microsoft growth engine with capabilities across
all six Microsoft solution areas. Most internal NCS workloads run on Azure.

Google Cloud Platform (GCP): Strategic partner since 2023. NCS has over
200 Google Cloud Certified Professionals and a 100-strong APAC Google Cloud team.
NCS-GCP partnership covers AI transformation, data engineering and cloud
architecture across Singapore, Australia and APAC.

Amazon Web Services (AWS): Used for select client and internal workloads.
NCS engineers work across AWS services including EC2, S3, Lambda, RDS,
EKS and CloudFormation depending on client requirements.

## How do I get Microsoft Azure access?
1. Raise ServiceNow request: Access Request > Azure Subscription Access
2. Specify subscription name, resource group and required roles
3. Requires manager approval PLUS NCS Cybersecurity team review
4. Provisioning: 2 to 3 business days
5. Login via Azure SSO using your NCS Microsoft 365 credentials:
   https://portal.azure.com
6. Use your NCS email (firstname.lastname@ncs.com.sg) to sign in
Default role: Reader (view only). Write or Contributor access requires
additional business justification and senior manager approval.

## How do I get Google Cloud Platform access?
1. Raise ServiceNow request: Access Request > GCP Project Access
2. Specify GCP project name, required roles and business justification
3. NCS has a dedicated Google Cloud Alliance team managing GCP access
4. Requires manager and Cybersecurity team approval
5. Provisioning: 2 to 3 business days
6. Login via: https://console.cloud.google.com
7. Sign in with your NCS Microsoft 365 SSO (federated to Google)
GCP certifications are sponsored by NCS — ask your manager about
the Google Cloud certification programme after 3 months.

## How do I get AWS access?
1. Raise ServiceNow request: Access Request > AWS Console Access
2. Specify AWS account name, region and services required
3. Requires manager and NCS Cybersecurity team approval
4. Provisioning: 2 to 3 business days
5. Login via AWS SSO using your NCS credentials
6. Use MFA (Microsoft Authenticator) for all AWS console access
Production AWS environments require additional approval from the
NCS Infrastructure Lead and Cybersecurity team.

---

## CYBERSECURITY AND DATA PROTECTION

## What is NCS's approach to access security?
NCS holds the Data Protection Trustmark (DPTM) certification
from IMDA Singapore, confirming its accountable data protection practices.
NCS also holds BizSAFE STAR certification for workplace safety.
NCS partnered with ISTARI (a Temasek cybersecurity company) and
Mandiant (now part of Google Cloud) for advanced cybersecurity services.
All access at NCS is governed by:
- Role-Based Access Control (RBAC)
- Principle of Least Privilege
- Mandatory MFA for all cloud and production systems
- Regular access reviews every quarter
- Automatic access revocation on resignation or role change

## What happens to my access when I change projects?
When you move to a new project your old project access is reviewed.
Access to the old project repositories and tools may be revoked.
Your manager submits an access modification request via ServiceNow.
New project access is provisioned through the standard request process.
Always raise a ServiceNow request for any access changes needed.

---

## DEFAULT ACCESS BY ROLE

## What access do I get automatically on Day 1?
All NCSI India and NCS Singapore employees receive on Day 1:
- NCS Microsoft 365 (Outlook, Teams, OneDrive, SharePoint)
- Microsoft Intune managed device
- Cisco AnyConnect VPN
- Darwinbox HRMS (India) or NCS HR Portal (Singapore)
- NCS Learning Management System (LMS)
- ServiceNow (for raising IT and access requests)

## What additional access do Software Engineers get?
After submitting ServiceNow requests (approved by manager):
- GitHub Enterprise or project repository (read access initially)
- Jira Software (project-specific board access)
- Confluence (project space access)
- Azure DevOps or CI/CD pipeline access (project-specific)
- Development environment cloud access (Azure Dev or GCP Dev)
- Development database read access (never production by default)

## What access do Senior Engineers and Tech Leads get?
All of the above plus (subject to approval):
- GitHub repository write and merge access
- Staging environment cloud access
- Azure or GCP pre-production environments
- Read access to staging databases
- Jira project admin access for their team

## What access do Cloud and DevOps Engineers get?
All standard access plus (subject to Cybersecurity team approval):
- Azure Contributor or GCP Editor role on assigned subscriptions
- Kubernetes cluster access (AKS or GKE)
- CI/CD pipeline admin access
- Infrastructure-as-Code (Terraform) repository access
- Monitoring tools (Azure Monitor, Grafana, PagerDuty)
Production access for DevOps engineers requires:
- Written justification submitted via ServiceNow
- Manager approval
- NCS Cybersecurity team approval
- Evidence of NCS security training completion

---

## NCS DELIVERY CENTRES

## Where are the NCS delivery centres relevant to India employees?
NCS operates delivery centres across Asia Pacific including Pune (India),
Hanoi (Vietnam), Manila (Philippines), Chengdu (China) and Guangzhou (China).
The Pune delivery centre at Hinjewadi is a key Microsoft collaboration hub
as part of NCS's 2024 expanded Microsoft partnership.
India NCSI employees in Pune support clients across Singapore, Australia
and the wider APAC region through these delivery model arrangements.

---

## CONTACT FOR ACCESS ISSUES

## Who do I contact if I have access problems?
Singapore (NCS):
IT Helpdesk: +65 6556 8000 (ask for IT Support)
Email: itsupport@ncs.com.sg
ServiceNow: login with NCS Microsoft 365 SSO
Official NCS email domain: @ncs.com.sg
NCS Security alerts: security@ncs.com.sg

India (NCSI Pune):
IT Support Desk: 5th Floor, IT-07 Building, Blue Ridge Township,
Hinjewadi Phase 1, Pune 411057
Raise ticket via ServiceNow using your NCS Microsoft 365 SSO
Email: itsupport@ncs.com.sg

Important: NCS official emails always come from @ncs.com.sg addresses.
If you receive any suspicious access-related emails from other domains
report them immediately to security@ncs.com.sg.
NCS will never ask you for passwords via email or Teams chat.