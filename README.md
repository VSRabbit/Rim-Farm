# Rim Farm

[English](README.md) | [简体中文](README_zh.md)

## Project Overview
**Rim Farm** is an innovative hydroponic farming project, integrating intelligent control technology, designed to allow people to grow vegetables and fruits in almost any environment.

### Project Background
As globalization progresses, the vulnerability of food supply chains has become increasingly apparent. Sudden events such as natural disasters, pandemics, or political conflicts can disrupt traditional agricultural production, leading to food shortages. At the same time, rapid urbanization has distanced many people from traditional agriculture, making it harder to access fresh, safe, and healthy food. **Rim Farm** ensures that vegetables and fruits can be grown reliably even in extreme conditions.

### Key Features

- **Green & Low-carbon**: Uses renewable energy sources like solar and wind power
- **Smart Control**: Features advanced automation and sensor systems
- **Cost-effective**: Uses affordable and easily available materials
- **Adaptable**: Works in various environments (indoor/outdoor)
- **Community-focused**: Enables collective farming projects

### Future Outlook
The **Rim Farm** project will continue to evolve, focusing on reducing costs, improving technology, and achieving full automation. Through ongoing innovation, we aim to address global food crises and promote sustainable agriculture.

### Join Us
If you are interested in **Rim Farm**, we welcome your participation in development, testing, and feedback.

---
> *"Let's plant the future together."*

### Configuration

1. Copy `config/config_example.json` to `config/config.json` and fill in your settings.
2. Optionally set the environment variable `RIM_FARM_EMAIL_PASSWORD` to keep the email password out of the config file (it takes precedence over the config value).
3. Install Python dependencies with `pip install -r requirements.txt`; the camera module requires the system tool `libcamera-jpeg` (part of the Raspberry Pi OS camera stack).
4. Run `python src/main.py` — the config file is resolved relative to the project root, so it can be started from any directory.

### Progress Tracking

| Feature           | Development Status |
|-------------------|--------------------|
| Pump control      | ✅ Completed       |
| Camera recording  | ✅ Completed       |
| Email subscription| ✅ Completed       |
