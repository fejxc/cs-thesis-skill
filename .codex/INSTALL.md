# Installing CS Thesis Skill for Codex

通过 Codex 的原生技能目录机制启用「计算机硕博毕业论文写作助手」。

## 安装步骤

1. **克隆仓库：**
   ```bash
   git clone -b zstu-master-word https://github.com/fejxc/cs-thesis-skill.git ~/.agents/repos/cs-thesis-skill
   ```

2. **创建技能符号链接（macOS / Linux）：**
   ```bash
   mkdir -p ~/.agents/skills
   for d in ~/.agents/repos/cs-thesis-skill/skills/*/; do
     name=$(basename "$d")
     ln -sfn "$d" ~/.agents/skills/"$name"
   done
   ```

   **Windows (PowerShell)：**
   ```powershell
   $repo = "$env:USERPROFILE\.agents\repos\cs-thesis-skill"
   $target = "$env:USERPROFILE\.agents\skills"
   New-Item -ItemType Directory -Force -Path $target | Out-Null
   Get-ChildItem "$repo\skills" -Directory | ForEach-Object {
     cmd /c mklink /J "$target\$($_.Name)" "$($_.FullName)"
   }
   ```

3. **重启 Codex** 后即可自动发现技能。

## 更新

```bash
cd ~/.agents/repos/cs-thesis-skill && git pull
```
