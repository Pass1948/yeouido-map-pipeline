using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Longer shadows for the scene this sits in. The distance lives in the URP asset that all scenes share,
/// so it is changed only while one camera draws. URP raises endCameraRendering from Dispose, also after an exception.
[ExecuteAlways]
public class YMTopViewShadow : MonoBehaviour
{
    public float distance = 200;
    UniversalRenderPipelineAsset changed;
    float saved;

    void OnEnable()
    {
        RenderPipelineManager.beginCameraRendering += Begin;
        RenderPipelineManager.endCameraRendering += End;
        RenderPipelineManager.endContextRendering += EndFrame;
    }

    void OnDisable()
    {
        RenderPipelineManager.beginCameraRendering -= Begin;
        RenderPipelineManager.endCameraRendering -= End;
        RenderPipelineManager.endContextRendering -= EndFrame;
        Restore();
    }

    void Begin(ScriptableRenderContext context, Camera cam)
    {
        Restore();
        if (cam.cameraType == CameraType.Preview) return;
        changed = UniversalRenderPipeline.asset;
        if (!changed) return;
        saved = changed.shadowDistance;
        changed.shadowDistance = distance;
    }

    void End(ScriptableRenderContext context, Camera cam) => Restore();
    void EndFrame(ScriptableRenderContext context, System.Collections.Generic.List<Camera> cams) => Restore();

    void Restore()
    {
        if (changed) changed.shadowDistance = saved;
        changed = null;
    }
}
