bl_info = {
    "name": "Logo Résistance → 182 cubes motif exact (k-means) - safe v1",
    "author": "Elie",
    "version": (1, 8),
    "blender": (3, 0, 0),
    "location": "3D View > Sidebar > LogoGrid",
    "description": "Créer 182 cubes via k-means + popup safe",
    "category": "Development",
}

import bpy, os, json, random
from mathutils import Vector

# ---------- paramètres ----------
NUM_CUBES = 182
SPACING = 0.2
THRESHOLD = 0.5
MAX_ITER = 20

blend_dir = os.path.dirname(bpy.data.filepath) or os.getcwd()
PNG_PATH = os.path.join(blend_dir, "logo60x60.png")
json_path = os.path.join(blend_dir, "actions.json")

# ---------- charger actions ----------
try:
    with open(json_path, 'r', encoding='utf-8') as f:
        ACTIONS = json.load(f).get("actions", [])
except Exception:
    ACTIONS = []

if not ACTIONS:
    ACTIONS = [{"id": i+1, "titre": f"Action {i+1}", "code": "print('Hello')"} for i in range(NUM_CUBES)]

# ---------- utilitaires ----------
def ensure_principled(node_tree):
    nodes = node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
        out = nodes.get("Material Output")
        if out:
            try:
                node_tree.links.new(bsdf.outputs[0], out.inputs[0])
            except Exception:
                pass
    return bsdf

def reset_all_cubes():
    base_mat = bpy.data.materials.get("LogoCube_Base_Mat")
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and "action_id" in obj:
            try: obj.scale = (1,1,1)
            except Exception: pass
            try:
                if base_mat:
                    obj.data.materials[0] = base_mat
            except Exception: pass

# ---------- kmeans ----------
def kmeans(points, k=NUM_CUBES, max_iter=MAX_ITER):
    if len(points) <= k:
        pts = list(points)
        while len(pts) < k:
            pts.append(random.choice(points))
        return pts[:k]
    centroids = random.sample(points, k)
    for _ in range(max_iter):
        clusters = [[] for _ in range(k)]
        for p in points:
            dists = [(p[0]-c[0])**2 + (p[1]-c[1])**2 for c in centroids]
            idx = dists.index(min(dists))
            clusters[idx].append(p)
        new_centroids = []
        for cluster in clusters:
            if cluster:
                avg_x = sum(p[0] for p in cluster)/len(cluster)
                avg_y = sum(p[1] for p in cluster)/len(cluster)
                new_centroids.append((avg_x, avg_y))
            else:
                new_centroids.append(random.choice(points))
        if new_centroids == centroids: break
        centroids = new_centroids
    return centroids

# ---------- popup ----------
class SHOW_TIP_DIALOG(bpy.types.Operator):
    bl_idname = "tips.show_tip_dialog"
    bl_label = "Tip Python"
    tip_text: bpy.props.StringProperty()

    def execute(self, context): return {'FINISHED'}
    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=600)
    def draw(self, context):
        layout = self.layout
        for line in self.tip_text.split("\n"):
            layout.label(text=line)

# ---------- création cubes safe ----------
class CREATE_LOGO_CUBES_SAFE(bpy.types.Operator):
    bl_idname = "tips.create_logo_cubes_safe"
    bl_label = "Créer 182 cubes (safe)"

    def execute(self, context):
        if not os.path.exists(PNG_PATH):
            self.report({'ERROR'}, f"PNG non trouvé : {PNG_PATH}")
            return {'CANCELLED'}

        img = bpy.data.images.load(PNG_PATH)
        w,h = img.size
        pixels = list(img.pixels)

        black_pixels = [(x,y) for y in range(h) for x in range(w)
                        if 0.2126*pixels[(y*w+x)*4] + 0.7152*pixels[(y*w+x)*4+1] + 0.0722*pixels[(y*w+x)*4+2] < THRESHOLD]

        if not black_pixels:
            self.report({'ERROR'}, "Aucun pixel noir trouvé.")
            return {'CANCELLED'}

        centroids = kmeans(black_pixels, k=NUM_CUBES)

        min_x = min(p[0] for p in black_pixels)
        max_x = max(p[0] for p in black_pixels)
        min_y = min(p[1] for p in black_pixels)
        max_y = max(p[1] for p in black_pixels)
        width = max_x - min_x + 1
        height = max_y - min_y + 1

        base_mat = bpy.data.materials.get("LogoCube_Base_Mat")
        if base_mat is None:
            base_mat = bpy.data.materials.new("LogoCube_Base_Mat")
            base_mat.use_nodes = True
            bsdf = ensure_principled(base_mat.node_tree)
            try: bsdf.inputs["Base Color"].default_value = (0.8,0.8,0.8,1)
            except Exception: pass

        highlight_mat = bpy.data.materials.get("Logo_Highlight_Mat")
        if highlight_mat is None:
            highlight_mat = bpy.data.materials.new("Logo_Highlight_Mat")
            highlight_mat.use_nodes = True
            bsdf_h = ensure_principled(highlight_mat.node_tree)
            try:
                bsdf_h.inputs["Base Color"].default_value = (1.0,0.3,0.3,1)
                bsdf_h.inputs["Emission"].default_value = (0.2,0.05,0.05,1)
                bsdf_h.inputs["Emission Strength"].default_value = 0.5
            except Exception: pass

        col_name = "LogoCubes"
        col = bpy.data.collections.get(col_name)
        if col is None:
            col = bpy.data.collections.new(col_name)
            bpy.context.scene.collection.children.link(col)

        for idx, (x,y) in enumerate(centroids):
            tip = ACTIONS[idx % len(ACTIONS)]
            nx = ((x - min_x)/width - 0.5)*w*SPACING
            ny = ((y - min_y)/height - 0.5)*h*SPACING

            mesh = bpy.data.meshes.new(f"CubeMesh_{idx}")
            verts = [(-SPACING/2,-SPACING/2,-SPACING/2),
                     ( SPACING/2,-SPACING/2,-SPACING/2),
                     ( SPACING/2, SPACING/2,-SPACING/2),
                     (-SPACING/2, SPACING/2,-SPACING/2),
                     (-SPACING/2,-SPACING/2, SPACING/2),
                     ( SPACING/2,-SPACING/2, SPACING/2),
                     ( SPACING/2, SPACING/2, SPACING/2),
                     (-SPACING/2, SPACING/2, SPACING/2)]
            faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,3,7,4)]
            mesh.from_pydata(verts, [], faces)
            mesh.update()
            obj = bpy.data.objects.new(str(tip["id"]), mesh)
            obj.location = (nx, ny, 0)
            obj["action_id"] = str(tip["id"])
            obj.data.materials.append(base_mat)
            col.objects.link(obj)

            txt_data = bpy.data.curves.new(name=f"LabelCurve_{idx}", type='FONT')
            txt_data.body = tip["titre"]
            txt_data.size = 0.25
            txt_obj = bpy.data.objects.new(f"Label_{tip['id']}", txt_data)
            txt_obj.location = (nx + 0.3, ny, 0.25)
            txt_obj["action_id"] = str(tip["id"])
            col.objects.link(txt_obj)

        self.report({'INFO'}, f"{len(centroids)} cubes créés dans '{col_name}' (safe mode)")
        return {'FINISHED'}

# ---------- helper: push text ----------
def push_text_to_editor(name, text):
    t = bpy.data.texts.get(name)
    if t is None: t = bpy.data.texts.new(name)
    t.clear()
    t.write(text)

# ---------- click cube safe ----------
class CLICK_CUBE_SAFE(bpy.types.Operator):
    bl_idname = "tips.click_cube_safe"
    bl_label = "Cliquer cube/texte"

    def execute(self, context):
        obj = context.active_object
        if obj is None:
            self.report({'WARNING'}, "Sélectionner un cube ou texte")
            return {'CANCELLED'}

        if obj.type in {'FONT', 'CURVE'}:
            target_id = obj.get("action_id")
            if not target_id:
                self.report({'WARNING'}, "Texte sans action_id")
                return {'CANCELLED'}
            found = next((o for o in bpy.data.objects if o.type=='MESH' and o.get("action_id")==target_id), None)
            if found: obj = found
            else:
                self.report({'WARNING'}, "Cube associé introuvable")
                return {'CANCELLED'}

        if obj.type != 'MESH' or "action_id" not in obj:
            self.report({'WARNING'}, "Sélectionner un cube créé par le système")
            return {'CANCELLED'}

        reset_all_cubes()
        try: obj.scale = (1.3,1.3,1.3)
        except Exception: pass

        highlight_mat = bpy.data.materials.get("Logo_Highlight_Mat")
        if highlight_mat:
            try: obj.data.materials[0] = highlight_mat
            except Exception: pass

        tip_id = obj.get("action_id")
        tip = next((t for t in ACTIONS if str(t['id'])==tip_id), None)
        if not tip:
            self.report({'WARNING'}, "Tip introuvable")
            return {'CANCELLED'}

        print("\n" + "="*40)
        print(f"Tip ID: {tip['id']} - {tip.get('titre','')}")
        print("-"*40)
        print(tip.get("code",""))
        print("="*40 + "\n")

        push_text_to_editor(f"tip_{tip['id']}", f"# {tip.get('titre','')}\n\n{tip.get('code','')}")
        bpy.ops.tips.show_tip_dialog('INVOKE_DEFAULT', tip_text=f"{tip['id']}: {tip['titre']}\n\n{tip.get('code','')}")

        try: context.scene.xp += 1
        except Exception: pass
        self.report({'INFO'}, f"XP +1 (total={context.scene.xp})")
        return {'FINISHED'}

# ---------- UI panel ----------
class TIP_PANEL_SAFE(bpy.types.Panel):
    bl_label = "LogoGrid (safe)"
    bl_idname = "VIEW3D_PT_logo_safe"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "LogoGrid"

    def draw(self, context):
        layout = self.layout
        layout.operator("tips.create_logo_cubes_safe")
        layout.operator("tips.click_cube_safe")
        layout.label(text=f"XP: {context.scene.xp}")

# ---------- register ----------
classes = [SHOW_TIP_DIALOG, CREATE_LOGO_CUBES_SAFE, CLICK_CUBE_SAFE, TIP_PANEL_SAFE]

def init_props():
    scn = bpy.types.Scene
    if not hasattr(scn, "xp"):
        scn.xp = bpy.props.IntProperty(name="XP", default=0)
init_props()

def register():
    for c in classes: bpy.utils.register_class(c)
    init_props()

def unregister():
    for c in classes: bpy.utils.unregister_class(c)

if __name__ == "__main__":
    register()
