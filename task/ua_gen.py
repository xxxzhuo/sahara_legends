import ua_generator

class UA:
    @classmethod
    def new(cls):
        ua = ua_generator.generate(device='desktop', platform=('windows', 'macos'), browser=('chrome'))
        return ua.text