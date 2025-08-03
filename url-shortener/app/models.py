# TODO: Implement your data models here
# Consider what data structures you'll need for:
# - Storing URL mappings
# - Tracking click counts
# - Managing URL metadata
class URLMapping:
    def __init__(self, original_url, short_code):
        self.original_url = original_url
        self.short_code = short_code
        self.click_count = 0
        self.created_at = datetime.utcnow()

    def increment_click(self):
        self.click_count += 1

    def to_dict(self):
        return {
            "url": self.original_url,
            "clicks": self.click_count,
            "created_at": self.created_at.isoformat()
        }