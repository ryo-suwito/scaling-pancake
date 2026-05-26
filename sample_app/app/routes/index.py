from sling import Resource

class Route(Resource):
    service = "example"

    def get(self, ctx):
        return self.relay(ctx)
