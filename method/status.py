import asyncio

from gdo.base.Method import Method
from gdo.audio.stt_services import PROFILES, inspect_socket, service_socket


class status(Method):
    def gdo_user_permission(self):
        return 'owner'

    def gdo_in_channels(self):
        return False

    def gdo_transactional(self):
        return False

    async def gdo_execute(self):
        async def line(instance):
            report = await inspect_socket(service_socket(instance))
            seen = report.get('last_success') or 'never'
            return (f"{instance}: {report['state']}; "
                    f"queued={report.get('queued', 'unknown')}; last_success={seen}")

        return self.reply('msg_stt_status', (' | '.join(
            await asyncio.gather(*(line(profile) for profile in PROFILES))),))
