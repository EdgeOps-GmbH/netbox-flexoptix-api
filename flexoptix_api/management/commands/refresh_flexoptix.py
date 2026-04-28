"""Refresh cached Flexoptix serial payloads."""

from django.core.management.base import BaseCommand

from flexoptix_api.client import FlexoptixError, get_serial
from flexoptix_api.models import FlexoptixSerial


class Command(BaseCommand):
    help = "Refresh cached Flexoptix serial payloads."

    def add_arguments(self, parser):
        parser.add_argument(
            "--serial",
            action="append",
            default=[],
            metavar="SERIAL",
            help="Refresh only the given serial(s). May be repeated.",
        )
        parser.add_argument(
            "--all",
            action="store_true",
            help="Refresh all cached serials.",
        )

    def handle(self, *args, **opts):
        serials = list(opts["serial"])
        if opts["all"]:
            serials.extend(FlexoptixSerial.objects.values_list("serial", flat=True))
        if not serials:
            self.stderr.write("Specify --serial <s> or --all.")
            return

        for serial in sorted(set(serials)):
            try:
                get_serial(serial, force_refresh=True)
                self.stdout.write(f"OK   {serial}")
            except FlexoptixError as exc:
                self.stderr.write(f"FAIL {serial}: {exc}")
