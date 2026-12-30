shader_type canvas_item;
#include "res://assets/shaders/room_band.gdshaderinc"
// Moves parts of a painted layer: the picture is looked up a little to the side, as far as the
// motion map says for that spot (red: sways in the wind, green: leaves rustle, blue: Rey pushes it
// aside). Where the map is black the painting stands still. The maps were drawn by
// blender/rey_art/painted_motion.py, retired with the old room code (in git history up to dbc0d4f).

global uniform vec2 player_position;

uniform sampler2D motion_map : filter_linear, repeat_disable;
uniform bool has_map = true;
uniform vec4 map_rect = vec4(0.0, 0.0, 1.0, 1.0);  // Where the map lies, in the layer's pixels.
uniform vec2 strip_origin = vec2(0.0);             // Where this image's corner is, in the layer's pixels.
uniform vec3 base_weights = vec3(0.0);             // Used instead of a map when there is none.
uniform float sway_px = 10.0;
uniform float rustle_px = 2.4;
uniform float push_px = 26.0;                      // 0 on layers Rey can't touch.
uniform float push_reach = 90.0;
uniform float strength = 1.0;                      // 0 shows the painting exactly as it was painted.
const float LOOP_SECONDS = 12.0;
const vec2 BODY_MIDDLE = vec2(0.0, -72.0);         // Rey's middle, from his feet.
const float PUSH_SHAPE = 1.65;                      // Makes the strongest push about push_px.

varying vec2 world_position;
varying vec4 vertex_color;  // In fragment(), COLOR already holds texture x vertex colour.

void vertex() {
	vertex_color = COLOR;
	world_position = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

vec2 wind(vec2 p, float sway, float rustle) {
	float turn = TAU * TIME / LOOP_SECONDS;
	float slow = 0.62 * sin(turn * 2.0 + p.x * 0.0045 - p.y * 0.004) + 0.38 * sin(turn * 5.0 + p.x * 0.011 - p.y * 0.009);
	float lift = 0.22 * cos(turn * 2.0 + p.x * 0.006);
	vec2 flutter = vec2(sin(turn * 9.0 + p.x * 0.055 + p.y * 0.035), cos(turn * 8.0 + p.x * 0.04 - p.y * 0.06));
	return sway * sway_px * vec2(slow, lift) + rustle * rustle_px * flutter;
}

void fragment() {
	// Where this point is in the painting (from its texture, so a mirrored or moved copy of the
	// picture sways exactly as the picture itself does).
	vec2 layer_position = strip_origin + UV / TEXTURE_PIXEL_SIZE;
	vec3 weights = has_map ? texture(motion_map, (layer_position - map_rect.xy) / map_rect.zw).rgb : base_weights;
	vec2 offset = wind(layer_position, weights.r, weights.g);
	// He parts what is in front of his body (his origin is at his feet).
	vec2 away = (world_position - (player_position + BODY_MIDDLE)) / push_reach;
	offset.x += weights.b * push_px * away.x * PUSH_SHAPE * exp(-dot(away, away));
	COLOR = texture(TEXTURE, UV - offset * strength * TEXTURE_PIXEL_SIZE) * vertex_color;
	COLOR.a *= room_band(world_position.x);
}
