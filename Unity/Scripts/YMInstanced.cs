using UnityEngine;

/// On the map root. Trees and props share a few meshes, and a property block moves a renderer from the SRP batcher
/// to GPU instancing, so many copies go out in one draw call. Unity does not save property blocks, hence a script.
[ExecuteAlways]
public class YMInstanced : MonoBehaviour
{
    void OnEnable()
    {
        var block = new MaterialPropertyBlock();
        block.SetFloat("_YMInstanced", 1);
        // Shared pieces are the renderers that are not static; buildings and ground stay with the SRP batcher.
        foreach (var r in GetComponentsInChildren<MeshRenderer>(true))
            if (!r.gameObject.isStatic) r.SetPropertyBlock(block);
    }
}
