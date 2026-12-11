import { Keyboard } from "lucide-react"
import { IconButton } from "@/components/ui/button"
import { useToggle } from "@uidotdev/usehooks"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "./ui/dialog"
import useHotKey from "@/hooks/useHotkey"
import { useI18n } from "@/i18n"

interface ShortcutProps {
  content: string
  keys: string[]
}

function ShortCut(props: ShortcutProps) {
  const { content, keys } = props

  return (
    <div className="flex justify-between">
      <div>{content}</div>
      <div className="flex gap-[8px]">
        {keys.map((k) => (
          // TODO: 优化快捷键显示
          <div className="border px-2 py-1 rounded-lg" key={k}>
            {k}
          </div>
        ))}
      </div>
    </div>
  )
}

const isMac = function () {
  return /macintosh|mac os x/i.test(navigator.userAgent)
}

const CmdOrCtrl = () => {
  return isMac() ? "Cmd" : "Ctrl"
}

export function Shortcuts() {
  const [open, toggleOpen] = useToggle(false)
  const { t } = useI18n()

  useHotKey("h", () => {
    toggleOpen()
  })

  return (
    <Dialog open={open} onOpenChange={toggleOpen}>
      <DialogTrigger asChild>
        <IconButton tooltip={t("hotkeys")}>
          <Keyboard />
        </IconButton>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t("hotkeys")}</DialogTitle>
          <div className="flex gap-2 flex-col pt-4">
            <ShortCut content={t("hotkeyPan")} keys={[t("spaceDrag")]} />
            <ShortCut content={t("hotkeyReset")} keys={["Esc"]} />
            <ShortCut content={t("hotkeyBrushDown")} keys={["["]} />
            <ShortCut content={t("hotkeyBrushUp")} keys={["]"]} />
            <ShortCut content={t("hotkeyOriginal")} keys={[t("holdTab")]} />

            <ShortCut content={t("hotkeyUndo")} keys={[CmdOrCtrl(), "Z"]} />
            <ShortCut content={t("hotkeyRedo")} keys={[CmdOrCtrl(), "Shift", "Z"]} />
            <ShortCut content={t("hotkeyCopy")} keys={[CmdOrCtrl(), "C"]} />
            <ShortCut content={t("hotkeyPaste")} keys={[CmdOrCtrl(), "V"]} />
            <ShortCut content={t("hotkeyManual")} keys={["Shift", "R"]} />
            <ShortCut content={t("hotkeyHotkeys")} keys={["H"]} />
            <ShortCut content={t("hotkeySettings")} keys={["S"]} />
            <ShortCut content={t("hotkeyFileManager")} keys={["F"]} />
          </div>
        </DialogHeader>
      </DialogContent>
    </Dialog>
  )
}

export default Shortcuts
