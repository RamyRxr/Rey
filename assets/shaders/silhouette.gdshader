shader_type canvas_item;
render_mode blend_add;
// A drawing's shape in one glowing colour (a dash's trail): its outline from the texture's alpha,
// faded by the node's modulate alpha. COLOR already holds the texture times the modulate.

uniform vec3 tint : source_color = vec3(0.5, 0.95, 1.0);
uniform float strength = 1.0;

void fragment() {
	COLOR = vec4(tint * strength, COLOR.a);
}
