import { useState } from "react"
import useResolution from "@/hooks/useResolution"
import { useI18n } from "@/i18n"

type FileSelectProps = {
  onSelection: (file: File) => void
}

export default function FileSelect(props: FileSelectProps) {
  const { onSelection } = props

  const [uploadElemId] = useState(`file-upload-${Math.random().toString()}`)

  const resolution = useResolution()
  const { t, brandName, tagline } = useI18n()

  function onFileSelected(file: File) {
    if (!file) {
      return
    }
    // Skip non-image files
    const isImage = file.type.match("image.*")
    if (!isImage) {
      return
    }
    try {
      // Check if file is larger than 20mb
      if (file.size > 20 * 1024 * 1024) {
        throw new Error(t("fileTooLarge"))
      }
      onSelection(file)
    } catch (e) {
      // eslint-disable-next-line
        alert(t("errorPrefix", { message: (e as any).message }))
    }
  }

  return (
    <div className="absolute flex w-screen h-screen justify-center items-center pointer-events-none">
      <label
        htmlFor={uploadElemId}
        className="grid bg-card/80 border border-dashed border-primary/50 rounded-2xl min-w-[560px] shadow-lg shadow-black/20 hover:border-primary hover:bg-primary/10 pointer-events-auto"
      >
        <div
          className="grid p-14 w-full h-full justify-items-center gap-3"
          onDragOver={(ev) => {
            ev.stopPropagation()
            ev.preventDefault()
          }}
        >
          <img src="/favicon.svg" alt="" className="h-16 w-16" />
          <div className="text-2xl font-semibold tracking-wide">{brandName}</div>
          <div className="text-sm text-muted-foreground">{tagline}</div>
          <input
            className="hidden"
            id={uploadElemId}
            name={uploadElemId}
            type="file"
            onChange={(ev) => {
              const file = ev.currentTarget.files?.[0]
              if (file) {
                onFileSelected(file)
              }
            }}
            accept="image/png, image/jpeg"
          />
          <p className="text-center text-base">
            {resolution === "desktop" ? t("clickOrDrag") : t("tapToLoad")}
          </p>
          <p className="text-center text-xs text-muted-foreground">{t("dropHint")}</p>
        </div>
      </label>
    </div>
  )
}
