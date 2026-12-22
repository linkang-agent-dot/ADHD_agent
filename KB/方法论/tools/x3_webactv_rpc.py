import json,sys,urllib.request
U="http://localhost:27080/webactv/rpc"
def call(method,params=None,pid=30978):
    body=json.dumps({"playerId":pid,"request":{"id":"t","method":method,"params":params or {}}}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(U,data=body,headers={"Content-Type":"application/json"}),timeout=60).read())
if __name__=="__main__":
    r=call(sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {})
    json.dump(r,open(sys.argv[3] if len(sys.argv)>3 else "out.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
