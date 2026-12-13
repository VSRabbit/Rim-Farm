import os
import json
import time
from pathlib import Path
import imaplib
import smtplib
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
import email
from logger_utils import setup_logger

class EmailNotifier:
    def __init__(self, config, cam_path=None):
        self.logger = setup_logger("email", "email")
        self.email = config['sender_email']
        # The password may be provided via environment variable so it does
        # not have to be stored in the config file.
        self.password = os.environ.get("RIM_FARM_EMAIL_PASSWORD") or config['sender_password']
        self.subscribers = config['subscribers']
        # Use the camera module's save_path when provided, so email replies
        # always look at the same directory photos are written to.
        self.cam_path = Path(cam_path) if cam_path else Path("cam")
        self.last_imap_check = 0
        self.last_smtp_check = 0
        self.check_interval = 300  # 5 minutes
        self.imap = None
        self.smtp = None

    def ensure_imap_connection(self):
        """Ensure IMAP connection is active"""
        try:
            if self.imap:
                try:
                    self.imap.noop()
                    return True
                except:
                    self.logger.debug("IMAP connection lost")
                    
            # Create new IMAP connection
            self.imap = imaplib.IMAP4_SSL("imap.qq.com", 993)
            self.imap.login(self.email, self.password)
            # Select the mailbox right away: when this runs as a mid-loop
            # reconnect, fetch/store must not fail for lack of a selected
            # mailbox.
            self.imap.select('INBOX')
            self.logger.info("IMAP connection established")
            return True
            
        except Exception as e:
            self.logger.error(f"IMAP connection failed: {str(e)}")
            self.imap = None
            return False

    def ensure_smtp_connection(self):
        """Ensure SMTP connection is active"""
        try:
            if self.smtp:
                try:
                    self.smtp.noop()
                    return True
                except:
                    self.logger.debug("SMTP connection lost")
                    
            # Create new SMTP connection
            self.smtp = smtplib.SMTP_SSL("smtp.qq.com", 465, timeout=30)
            self.smtp.login(self.email, self.password)
            self.logger.info("SMTP connection established")
            return True
            
        except Exception as e:
            self.logger.error(f"SMTP connection failed: {str(e)}")
            self.smtp = None
            return False

    def get_latest_images(self, num=6):
        """Get the latest num images"""
        try:
            if not self.cam_path.exists():
                self.logger.warning(f"Camera path not found: {self.cam_path}")
                return []
                
            self.logger.debug(f"Scanning for images in: {self.cam_path}")
            # is_file() excludes directories, symlinks and other special
            # files, so only regular photo files are ever considered.
            images = sorted(
                [f for f in self.cam_path.glob("*.jpg") if f.is_file()],
                key=lambda x: x.stat().st_mtime,
                reverse=True
            )
            
            selected_images = images[:num]
            self.logger.info(f"Found {len(selected_images)} images")
            return selected_images
            
        except Exception as e:
            self.logger.error(f"Error getting latest images: {str(e)}")
            return []
            
    def send_with_retry(self, msg, to_addr, max_retries=3):
        """Send email with retry mechanism"""
        for attempt in range(max_retries):
            try:
                # Create new connection for each attempt
                if hasattr(self, 'smtp'):
                    try:
                        self.smtp.quit()
                    except:
                        pass
                
                # Establish connection and send immediately
                self.smtp = smtplib.SMTP_SSL("smtp.qq.com", 465, timeout=30)
                self.smtp.login(self.email, self.password)
                self.logger.info("SMTP connection established")
                time.sleep(10)   # wait for stable connection
                # Send email
                self.smtp.sendmail(self.email, to_addr, msg.as_string())
                self.logger.info("SMTP send successful")
                
                # Close connection after sending
                try:
                    self.smtp.quit()
                except:
                    pass
                
                return True
                
            except Exception as e:
                self.logger.error(f"Send attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    self.logger.info(f"Waiting 15 seconds before retry {attempt + 2}")
                    time.sleep(15)
                    continue
                
        self.smtp = None
        return False

    def send_response(self, to_addr, images):
        """Send response email with images"""
        try:
            # Process the images first so the message body can report the
            # number of photos actually attached.
            total_size = 0
            attachments = []  # list of (filename, MIMEImage)

            for i, img_path in enumerate(images, 1):
                self.logger.debug(f"Processing image {i}/{len(images)}: {img_path.name}")
                try:
                    # Check the size on disk BEFORE reading: a huge file
                    # must never be loaded into memory (OOM guard).
                    try:
                        img_size = img_path.stat().st_size
                    except OSError as e:
                        self.logger.error(f"Failed to stat image {img_path}: {str(e)}")
                        continue

                    # Check individual image size (5MB limit)
                    if img_size > 5 * 1024 * 1024:
                        self.logger.warning(f"Skipping {img_path.name}: size {img_size/1024/1024:.1f}MB exceeds 5MB limit")
                        continue

                    # Check accumulated size
                    if total_size + img_size > 20 * 1024 * 1024:
                        self.logger.warning("Total size would exceed 20MB limit, stopping here")
                        break

                    with open(img_path, 'rb') as f:
                        img_data = f.read()

                    # MIMEImage raises on data that is not a recognizable
                    # image; skip corrupt files individually instead of
                    # failing the whole reply (which would be retried
                    # forever and block the mail loop).
                    img = MIMEImage(img_data)
                    img.add_header('Content-Disposition', 'attachment', filename=img_path.name)
                    attachments.append((img_path.name, img))
                    total_size += len(img_data)

                except Exception as e:
                    self.logger.error(f"Failed to process image {img_path}: {str(e)}")
                    continue

            msg = MIMEMultipart()
            msg['Subject'] = 'Plant Photos Response'
            msg['From'] = self.email
            msg['To'] = to_addr

            if attachments:
                msg.attach(MIMEText(f"Here are the latest {len(attachments)} photos.", 'plain'))
                for name, img in attachments:
                    msg.attach(img)
                self.logger.info(f"Attempting to send email with {len(attachments)} images ({total_size/1024/1024:.1f}MB)")
            else:
                # Nothing fits within the size limits: answer with a plain
                # text notice so the request is resolved (and marked read)
                # instead of being retried forever.
                self.logger.warning("No images available within size limits; sending text-only notice")
                msg.attach(MIMEText("No photos are currently available within the size limits.", 'plain'))

            # Send email with retry mechanism
            try:
                if self.send_with_retry(msg, to_addr):
                    self.logger.info(f"Successfully sent response to {to_addr}")
                    return True
                else:
                    self.logger.error("All send attempts failed")
                    return False

            except Exception as e:
                self.logger.error(f"Failed to send response: {str(e)}")
                return False

        except Exception as e:
            self.logger.error(f"Failed to send response: {str(e)}")
            return False

    def process_email(self, num):
        """Process a single email and send response if needed

        Args:
            num: Email message number/ID

        Returns:
            "processed": the message was fully handled (a reply was sent,
                         or it is not a request and can be marked as read);
            "failed":    processing failed; leave the message unread so it
                         is retried on the next cycle.
        """
        # Get email content
        resp_type, msg = self.imap.fetch(num, '(RFC822)')
        if resp_type != 'OK' or not msg or not isinstance(msg[0], tuple):
            self.logger.error(f"Fetch failed for message {num}")
            return "failed"

        email_body = msg[0][1]
        email_message = email.message_from_bytes(email_body)

        # Decode the subject from ALL encoded segments; a missing or
        # malformed Subject must not break the loop.
        subject = ""
        try:
            raw_subject = email_message["Subject"]
            if raw_subject is not None:
                parts = []
                for data, charset in decode_header(raw_subject):
                    if isinstance(data, bytes):
                        parts.append(data.decode(charset or "utf-8", errors="replace"))
                    else:
                        parts.append(data)
                subject = "".join(parts)
        except Exception as e:
            self.logger.warning(f"Could not decode Subject of message {num}: {e}")

        try:
            from_addr = email.utils.parseaddr(email_message["From"])[1].lower()
        except Exception:
            from_addr = ""

        # Email addresses are case-insensitive; compare both sides lowered.
        subscribers_lower = {str(s).lower() for s in self.subscribers}

        # Check if this is a valid request
        if from_addr in subscribers_lower and "check" in subject.lower():
            self.logger.info(f"Processing check request from {from_addr}")
            images = self.get_latest_images()

            if images:
                if self.send_response(from_addr, images):
                    return "processed"
                else:
                    self.logger.error(f"Failed to send response to {from_addr}")
                    return "failed"
            else:
                self.logger.warning("No images available to send")
                return "failed"
        else:
            # Not a request (or not from a subscriber): handled, so it can
            # be marked as read instead of being re-fetched every cycle.
            self.logger.debug(f"Skipping email from {from_addr}, subject: {subject}")
            return "processed"

    def mark_seen(self, num):
        """Mark a message as read, reconnecting first if needed."""
        if not self.ensure_imap_connection():
            self.logger.error("Lost IMAP connection while trying to mark message as read")
            return
        try:
            self.imap.store(num, '+FLAGS', '\\Seen')
            self.logger.info(f"Message {num} marked as read")
        except Exception as e:
            self.logger.error(f"Failed to mark message {num} as read: {str(e)}")

    def check_emails(self):
        """Check new emails"""
        if not self.ensure_imap_connection():
            return

        try:
            self.imap.select('INBOX')
            _, messages = self.imap.search(None, 'UNSEEN')

            if not messages[0]:
                return

            for num in messages[0].split():
                try:
                    # Process email and send response
                    if self.process_email(num) == "processed":
                        self.mark_seen(num)

                except Exception as e:
                    self.logger.error(f"Error processing email {num}: {str(e)}")
                    continue

        except Exception as e:
            self.logger.error(f"Error checking emails: {str(e)}")
            self.imap = None  # Force reconnection next time

    def close(self):
        """Close all connections"""
        if self.imap:
            try:
                self.imap.logout()
            except:
                pass
                
        if self.smtp:
            try:
                self.smtp.quit()
            except:
                pass
                
        self.logger.info("All connections closed")

def start_email_service(config_path="config/config.json"):
    """Start email service"""
    logger = setup_logger("email", "email")
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        email_notifier = EmailNotifier(config['email'])
        
        while True:
            try:
                email_notifier.check_emails()
            except Exception as e:
                logger.error(f"Email check iteration failed: {str(e)}")
            time.sleep(300)  # Check every 5 minutes
            
    except Exception as e:
        logger.error(f"Failed to start email service: {str(e)}")

if __name__ == "__main__":
    start_email_service()
