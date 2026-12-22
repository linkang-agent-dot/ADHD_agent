from rigtest import *
for name,i in names.items():print(name,rest[i,:3,3].round(3))
prog=ctx.program(vertex_shader="""#version 330
in vec3 p;in vec2 u;out vec2 U;
void main(){U=u;gl_Position=vec4(p.x*10,(p.y-1.5)*10,-p.z,1.);}""",fragment_shader="""#version 330
uniform sampler2D tex;in vec2 U;out vec4 c;void main(){c=texture(tex,U);}""")
a=Image.open('C_0_0.png').convert('RGB')
tx=ctx.texture(a.size,3,a.tobytes());tx.use()
fb=ctx.simple_framebuffer((800,800));fb.use();fb.clear()
ctx.vertex_array(prog,[(ctx.buffer(v),'3f','p'),(ctx.buffer(uv),'2f','u')],ctx.buffer(f)).render()
Image.frombytes('RGB',fb.size,fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('measure.png')
