exec(open('verify.py',encoding='utf-8-sig').read().split(" shot('full'")[0].replace(' pg.goto',' pg.on("console",lambda m:print(m.type,m.text[:130]))\n pg.goto')+'''
 pg.wait_for_timeout(1600)
 print(pg.evaluate("()=>[cv.width,cv.height,cv.clientWidth,cv.clientHeight,gl.isContextLost(),gl.getError(),gl.drawingBufferWidth,data[2].count,!!data[2].tex]"))
 print(pg.evaluate("()=>{const b=new Uint8Array(4);gl.readPixels(500,300,1,1,gl.RGBA,gl.UNSIGNED_BYTE,b);return [String(cv.outerHTML).slice(0,160),getComputedStyle(cv).background,b.toString(),getComputedStyle(cv.parentElement).background,cv.toDataURL().length]}"))
 pg.screenshot(path="gl.png")
 b.close()
''')

