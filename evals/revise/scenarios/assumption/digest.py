"""Nightly digest job. Runs in the job runner, with no deadline."""

from notify import Sender


def send_digests(client, tenants):
    sender = Sender(client)
    for tenant in tenants:
        sender.send({"to": tenant.owner_email, "template": "digest"})
