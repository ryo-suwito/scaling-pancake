from sling import Resource, JSONResponse

class Route(Resource):
    def post(self, ctx):
        return JSONResponse({
            "received": ctx.body,
            "path": ctx.path,
            "method": ctx.method
        })
