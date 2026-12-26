"""Only the server in the item-schema arm uses this adapter."""

from ptc.ptcadapter import PTC as BaseServer
from records import describe_items


class PTC(BaseServer):
    def __init__(self, task):
        super().__init__(task)
        describe_items(self.tools)
