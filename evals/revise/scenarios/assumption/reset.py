"""Password reset endpoint of the back office."""

from notify import DeliveryError, Sender

# The web server kills a request that runs longer than this.
REQUEST_TIMEOUT_SECONDS = 10


def reset_password(client, user):
    """Runs inside the HTTP request. The page shows "mail sent" or an error."""
    message = {"to": user.email, "template": "password-reset"}
    try:
        Sender(client).send(message)
    except DeliveryError:
        return "error: could not send the mail, try again"
    return "mail sent"
