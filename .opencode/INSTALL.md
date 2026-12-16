# Installing CS Thesis Skill (fork) for OpenCode

## 安装步骤

1. **克隆仓库：**
   ```bash
   git clone -b zstu-master-word https://github.com/<your-fork>/cs-thesis-skill.git ~/.agents/repos/cs-thesis-skill
   ```

2. **链接技能目录：**
   ```bash
   mkdir -p ~/.config/opencode/skills
   for d in ~/.agents/repos/cs-thesis-skill/skills/*/; do
     name=$(basename "$d")
     ln -sfn "$d" ~/.config/opencode/skills/"$name"
   done
   ```

3. **在对话中触发技能：**
   - "帮我梳理硕士论文的主线和递进逻辑" → `thesis-writing-master`（S0）
   - "帮我定一个不超过23字的硕士学位论文题目并排雷" → `thesis-writing-master`（S1）
   - "帮我设计硕士论文纯三级目录框架" → `thesis-writing-master`（S2）
   - "帮我生成可编辑的毕业论文研究内容总图" → `thesis-figures-master`（工作流 A）
   - "画第 3 章关键问题图/方法框架图/实验结果图" → `thesis-figures-master`（工作流 B/C/D）
