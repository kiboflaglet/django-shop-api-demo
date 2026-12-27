from rest_framework.throttling import AnonRateThrottle


class LoginThrottle(AnonRateThrottle):
    """At most five login or register attempts a minute from one address."""

    scope = "login"
