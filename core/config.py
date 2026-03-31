import argparse
import os
import yaml
import sys

class Config:
    def __init__(self):
        # 1. Default values (Third Priority - YAML se pehle fallback ke liye)
        self.settings = {
            "FLASK_SECRET_KEY": "default_secret",
            "MIN_EMAIL_LENGTH": 5,
            "MIN_PASSWORD_LENGTH": 8,
            "MIN_NAME_LENGTH": 3
        }

        # 2. Load from YAML file (3rd Priority) [cite: 46, 51]
        try:
            if os.path.exists('config.yaml'):
                with open('config.yaml', 'r') as f:
                    yaml_config = yaml.safe_load(f)
                    if yaml_config:
                        self.settings.update(yaml_config)
        except Exception as e:
            print(f"Error loading YAML: {e}")

        # 3. Load from Environment Variables (2nd Priority) [cite: 45, 49]
        for key in self.settings.keys():
            env_val = os.environ.get(key)
            if env_val:
                self.settings[key] = env_val

        # 4. Load from Command Line Arguments (1st Priority) [cite: 44, 47]
        parser = argparse.ArgumentParser()
        parser.add_argument('--flask_secret_key', help='Flask Secret Key')
        parser.add_argument('--min_email_length', type=int, help='Min Email Length')
        parser.add_argument('--min_password_length', type=int, help='Min Password Length')
        parser.add_argument('--min_name_length', type=int, help='Min Name Length')
        
        # known_args use karte hain taaki flask ke apne args se conflict na ho
        args, unknown = parser.parse_known_args()

        if args.flask_secret_key: self.settings["FLASK_SECRET_KEY"] = args.flask_secret_key
        if args.min_email_length: self.settings["MIN_EMAIL_LENGTH"] = args.min_email_length
        if args.min_password_length: self.settings["MIN_PASSWORD_LENGTH"] = args.min_password_length
        if args.min_name_length: self.settings["MIN_NAME_LENGTH"] = args.min_name_length

    def get(self, key):
        return self.settings.get(key)

# Global instance taaki ise kahi bhi import kiya ja sake [cite: 12]
config = Config()
