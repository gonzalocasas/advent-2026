"""Start one local Blender render at a time without blocking the viewer."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock, Thread
from uuid import UUID, uuid4
import os
import shutil
import subprocess

from fastapi import HTTPException
from fastapi.responses import FileResponse, JSONResponse

from .scene_export import export_scene

VIEWS = {
    "village-at-dusk.png": "Whole village",
    "village-close-up.png": "Village close-up",
    "facade-detail.png": "Facade detail",
    "village-exploded.png": "Exploded",
    "base-board-box.png": "Base board box",
    "wiring-underneath.png": "Wiring underneath",
}


def blender_executable():
    override = os.environ.get("ADVENT_BLENDER")
    if override:
        return shutil.which(override)
    return (shutil.which("blender")
            or shutil.which("/Applications/Blender.app/Contents/MacOS/Blender"))


def install_render_routes(app, layouts, parameters, order, selection, output):
    output=output.resolve()
    lock=Lock()
    job={"status":"idle"}
    no_cache={"Cache-Control":"no-store"}

    def status():
        with lock:
            return JSONResponse(job.copy(),headers=no_cache)

    def render(job_id, variant, day, executable):
        try:
            output.mkdir(parents=True,exist_ok=True)
            with TemporaryDirectory(prefix=".blender-",dir=output) as workspace:
                work=Path(workspace)
                source=work/"scene.json"
                images=work/"images"
                export_scene(source,layouts[variant],parameters,order,day,variant)
                script=Path(__file__).with_name("blender_stills.py")
                env={**os.environ,"BLENDER_USER_RESOURCES":str(work/"blender-profile")}
                with (work/"blender.log").open("w+") as log:
                    result=subprocess.run(
                        [executable,"--factory-startup","-b","-t","6","--python-exit-code","1",
                         "-P",str(script),"--",str(source),str(images)],
                        env=env,stdout=log,stderr=subprocess.STDOUT,timeout=480,check=False,
                    )
                    if result.returncode or not all((images/name).is_file() for name in VIEWS):
                        log.seek(0)
                        print(log.read()[-4000:],flush=True)
                        raise RuntimeError("Blender did not finish the images. See the viewer terminal.")
                images.rename(output/job_id)
        except subprocess.TimeoutExpired:
            with lock:
                job.update(status="error",message="Blender took more than eight minutes.")
        except Exception as error:
            print(f"Village render failed: {error}",flush=True)
            with lock:
                job.update(status="error",message=str(error))
        else:
            with lock:
                job.update(status="done",views=[
                    {"label":label,"url":f"/render-image/{job_id}/{name}"}
                    for name,label in VIEWS.items()
                ])

    def start():
        with lock:
            if job["status"]=="running":
                return
            executable=blender_executable()
            if executable is None:
                job.update(status="error",message="Blender was not found. Set ADVENT_BLENDER to its executable.")
                return
            variant,day=selection()
            job_id=uuid4().hex
            job.clear()
            job.update(id=job_id,status="running",layout=variant,day=day)
            worker=Thread(target=render,args=(job_id,variant,day,executable),daemon=True)
            worker.start()

    def image(job_id: UUID, name: str):
        path=output/job_id.hex/name
        if name not in VIEWS or not path.is_file():
            raise HTTPException(404,"Render image not found.")
        return FileResponse(path,media_type="image/png")

    app.add_route("/render-status",status)
    app.add_route("/render-image/{job_id}/{name}",image)
    return start
