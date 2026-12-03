import asyncio, ssl, os, sys, aiohttp, edge_tts
async def say(text, voice, out, rate='+0%', pitch='+0Hz'):
    ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
    for k in range(3):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, connector=aiohttp.TCPConnector(ssl=ctx), proxy=os.environ.get('HTTPS_PROXY'))
            await c.save(out); return
        except Exception as e:
            print('retry', voice, e); await asyncio.sleep(2)
    raise SystemExit('tts failed')
if __name__ == '__main__':
    t, v, o = sys.argv[1:4]; r = sys.argv[4] if len(sys.argv) > 4 else '+0%'; p = sys.argv[5] if len(sys.argv) > 5 else '+0Hz'
    asyncio.run(say(t, v, o, r, p))
