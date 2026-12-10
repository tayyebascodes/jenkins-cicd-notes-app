# Assignment 3 – quick setup guide

## 0. Repo
Push this whole folder to a new GitHub repo (app.py, requirements.txt, Dockerfile, Jenkinsfile, tests/).
Edit `EMAIL_TO` in the Jenkinsfile first.

## 1. EC2
- Ubuntu 22.04, t2.micro/t3.small (t3.small is smoother), 20 GB disk.
- Security group inbound: 22 (SSH), 8080 (Jenkins), 5000 (app), all from your IP / 0.0.0.0/0 (GitHub webhooks need 8080 open to the internet).

## 2. Install Docker + Jenkins
```bash
sudo apt update && sudo apt install -y docker.io openjdk-17-jre curl git
sudo systemctl enable --now docker

sudo wget -O /usr/share/keyrings/jenkins-keyring.asc https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key
echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee /etc/apt/sources.list.d/jenkins.list
sudo apt update && sudo apt install -y jenkins

sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
```
Open http://<EC2-PUBLIC-IP>:8080, paste the password, install suggested plugins, create admin.

(If the EC2 has 1 GB RAM, add swap: `sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile`)

## 3. Plugins (Manage Jenkins → Plugins)
Git, GitHub, Pipeline, Docker Pipeline, Email Extension (emailext), JUnit. Restart if asked.

## 4. Email (Gmail)
1. Google Account → Security → 2-Step Verification on → App passwords → create one.
2. Manage Jenkins → Credentials → Global → Add: Username with password (your gmail + app password), ID `gmail`.
3. Manage Jenkins → System:
   - Jenkins URL: `http://<EC2-IP>:8080/`
   - Extended E-mail Notification: SMTP `smtp.gmail.com`, port `465`, tick *Use SSL*, credentials `gmail`.
   - Default user e-mail suffix: leave blank. Under "Jenkins Location", set System Admin e-mail to your gmail.
   - (Optional) E-mail Notification section: same SMTP, use "Test configuration" to confirm it works.

## 5. Pipeline job
New Item → Pipeline → Pipeline script from SCM → Git → repo URL → branch `*/main` → Script Path `Jenkinsfile`.
Build Triggers: tick **GitHub hook trigger for GITScm polling**.

## 6. GitHub webhook
Repo → Settings → Webhooks → Add: Payload URL `http://<EC2-IP>:8080/github-webhook/`, content type `application/json`, event "Just the push event".
(Public repo needs no credentials; private repo needs a PAT credential in Jenkins.)

## 7. Run & verify
- Click Build Now once, then `git commit` + `git push` to show the webhook trigger.
- App: http://<EC2-IP>:5000
- Check: `docker ps` shows `notes-app` and `notes-db`.
- Build page → Test Result, Artifacts (flake8.txt, report.xml).
- Check your inbox for the mail with report.xml attached. For a *failure* email, break a test (change "Notes App" in test) and push.

## Screenshots to put in the report
1. EC2 instance + security group
2. Jenkins dashboard / plugins installed
3. GitHub repo + webhook (green tick under Recent Deliveries)
4. Jenkinsfile in repo
5. Pipeline stage view (all green) + Console Output of each stage (lint report, build, docker ps, pytest output)
6. App running in browser on port 5000
7. Test Result page + archived artifacts
8. Email received (success) with attachment, and a failure email
9. Webhook-triggered build ("Started by GitHub push")

## Report outline
Cover page (name, reg no., class, course) → 1. Introduction → 2. Application description (Flask notes app + MySQL) → 3. Environment setup (EC2, Jenkins, plugins) → 4. GitHub + webhook → 5. Pipeline stages 1–5 (each: explanation + code snippet + screenshot) → 6. Results → 7. Challenges/conclusion → Appendix: app.py, Dockerfiles, tests/test_app.py, Jenkinsfile.

## Common problems
- `permission denied` on docker.sock → `sudo usermod -aG docker jenkins && sudo systemctl restart jenkins`
- Webhook 403/timeout → port 8080 not open to the internet, or Jenkins URL wrong.
- Email not sent → must use the Gmail *app password*, port 465 + SSL; check Manage Jenkins → System Log.
- Tests can't reach app → both containers must be on `notes-net` (the Jenkinsfile does this).
