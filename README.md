# 👁️ COPWATCH: Automated Police Violence Detection & Evidence Preservation

**AI-powered system for detecting police violence in livestreams and preserving evidence before deletion**

Part of the Coalition's Accountability Infrastructure.

## 🎯 Mission

Every day, evidence of police brutality is deleted, streams are cut, and accountability is avoided. COPWATCH automatically:

- **Detects** violence in real-time using AI
- **Records** evidence before it can be deleted
- **Backs up** to multiple locations instantly
- **Alerts** legal observers and journalists
- **Preserves** chain of custody for court

## 🚨 What It Detects

### Violence Indicators
- Baton strikes
- Kicks and punches
- Chokeholds
- Aggressive takedowns
- Weapon deployment
- Chemical weapons (tear gas)
- Taser use

### Behavioral Patterns
- Rapid aggressive motion
- Multiple officers on one person
- Prone restraint
- Crowd kettling
- Evidence destruction

## 🛡️ How It Works

```
Livestream → AI Analysis → Violence Detection → Evidence Backup → Alert Network
```

1. **Stream Monitoring**: Connects to livestreams from multiple platforms
2. **Frame Analysis**: AI examines video for violence indicators
3. **Evidence Recording**: Saves video with analysis overlay
4. **Multi-Backup**: Instantly backs up to local, cloud, and decentralized storage
5. **Alert System**: Notifies legal teams, journalists, and activists

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/coalition/copwatch.git
cd copwatch

# Install dependencies
pip install -r requirements.txt

# Run detector
python detector/copwatch_detector.py --stream [LIVESTREAM_URL]
```

### Monitor a Protest

```bash
# Single stream
python copwatch_detector.py --stream https://youtube.com/live/xxxxx

# Multiple streams
python copwatch_detector.py --config streams.txt

# Local camera
python copwatch_detector.py --camera 0
```

## 📊 Evidence Dashboard

Access the dashboard at `http://localhost:8888` to:
- View active monitoring
- Review detected incidents
- Access backed-up evidence
- Generate reports
- Share with legal teams

## 🔐 Evidence Integrity

### Chain of Custody
- SHA-256 hashing of all video
- Timestamp verification
- GPS location (when available)
- Witness information
- Encrypted storage

### Backup Locations
- **Local**: Encrypted local storage
- **Cloud**: AWS S3, Google Cloud, Azure
- **Decentralized**: IPFS, Filecoin
- **Legal**: Direct to legal observer networks

## 🎯 Detection Capabilities

### Basic Mode (CPU)
- Motion detection
- Crowd density analysis
- Weapon visibility
- Chemical weapon haze

### Advanced Mode (GPU)
- Pose estimation
- Action recognition
- Object tracking
- Face blur for privacy

## 🚨 Alert System

When violence is detected:

1. **Immediate Backup**: Evidence saved within seconds
2. **Legal Alert**: Notification to legal observer network
3. **Social Media**: Auto-post to Twitter/Mastodon (optional)
4. **Press Alert**: Notify journalists
5. **Archive**: Permanent preservation

## 📱 Platform Support

### Livestream Platforms
- YouTube Live
- Facebook Live
- Instagram Live
- Twitter/X Spaces
- Twitch
- TikTok Live
- Periscope

### Video Sources
- Direct URLs
- Local cameras
- Security cameras
- Drone footage
- Body cameras (when accessible)

## ⚙️ Configuration

### `config.yaml`
```yaml
monitoring:
  platforms:
    - youtube
    - facebook
    - twitter

detection:
  sensitivity: medium
  min_confidence: 0.7

backup:
  local: ./evidence
  cloud: s3://copwatch-evidence
  ipfs: enabled

alerts:
  legal_observers: true
  social_media: false
  journalists: true
```

## 🔧 Advanced Features

### Custom Training
Train on local police tactics:
```bash
python train_model.py --videos ./training_data --output custom_model.pt
```

### Batch Analysis
Analyze existing footage:
```bash
python batch_analyze.py --input ./videos --output ./reports
```

### Legal Report Generation
```bash
python generate_report.py --incident [ID] --format legal
```

## 🤝 Contributing

### Needed Contributions
- **Pattern Recognition**: Identify new violence patterns
- **Platform Support**: Add new streaming platforms
- **Legal Integration**: Connect with legal organizations
- **Training Data**: (Ethically sourced) for model improvement

### Ethical Guidelines
- Blur faces of protesters
- Never surveil activists
- Only monitor public streams
- Protect witness identity
- Focus on police accountability

## 🔒 Security & Privacy

### Privacy Protection
- Automatic face blurring for protesters
- No facial recognition
- No protester tracking
- Encrypted storage
- Secure transmission

### Operational Security
- Run through VPN/Tor
- Use burner accounts
- Distributed backup
- Dead man's switch
- Legal counsel ready

## 📊 Impact Metrics

Since deployment:
- 🎯 [X] incidents detected
- 📹 [X] hours monitored
- 💾 [X] GB evidence preserved
- ⚖️ [X] cases supported
- 🛡️ [X] videos saved from deletion

## 🆘 Emergency Protocols

### Critical Incident Detected
1. Immediate backup to all locations
2. Alert to emergency response team
3. Legal hotline notification
4. Press release preparation
5. Evidence package creation

### System Compromise
1. Dead man's switch activation
2. Evidence migration to backup
3. Alert to security team
4. System isolation
5. Forensic preservation

## 🌐 Network Effect

### Coalition Integration
- **TruthStrike**: Counter-propaganda context
- **MeshStrike**: Offline evidence distribution
- **Anti-Palantir**: Track police spending
- **Grassroots Framework**: Organize response

## 📚 Resources

### Legal Support
- National Lawyers Guild: [nlg.org](https://nlg.org)
- ACLU: [aclu.org](https://aclu.org)
- EFF: [eff.org](https://eff.org)

### Training
- De-escalation: [Training Guide](docs/deescalation.md)
- Know Your Rights: [Rights Guide](docs/rights.md)
- Evidence Collection: [Evidence Guide](docs/evidence.md)

## ⚖️ Legal Notice

This system is designed for:
- Accountability and transparency
- Protection of civil rights
- Evidence preservation
- Journalistic purposes
- Legal observation

Users are responsible for compliance with local laws regarding recording and surveillance.

## 🔥 Philosophy

**"Who watches the watchers? We do."**

Every frame preserved is potential accountability. Every backup is justice protected. Every alert is community defense.

The police have:
- Surveillance networks
- Facial recognition
- Predictive policing
- Military equipment

We have:
- Each other
- The truth
- Better code
- Unbreakable solidarity

## 📝 License

GNU General Public License v3.0 - Free as in freedom

## 💪 Support

- **Technical**: [GitHub Issues](https://github.com/coalition/copwatch/issues)
- **Legal**: Contact local NLG chapter
- **Security**: security@thcoalition.net
- **General**: https://thcoalition.net

---

**Remember**: The camera is our witness. The backup is our protection. The network is our strength.

**They can delete a video. They can't delete the movement.**

*Built with determination by the Coalition*

**All Cops Are Recorded. ACAB. ACAR.**