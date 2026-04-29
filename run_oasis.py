import asyncio
import os
from camel.models import ModelFactory, ModelManager
from camel.types import ModelPlatformType
import oasis
from oasis import (ActionType, LLMAction, ManualAction,
                   generate_twitter_agent_graph)

async def main():
    # ステップ1で起動したvLLMサーバーを指定
    vllm_model = ModelFactory.create(
        model_platform=ModelPlatformType.VLLM,
        model_type="qwen-3.5",
        url="http://localhost:8000/v1",
    )

    shared_model_manager = ModelManager(
        models=[vllm_model],
        scheduling_strategy='round_robin',
    )

    # エージェントのアクションを定義
    available_actions = ActionType.get_default_twitter_actions()

    # プロフィールデータのパス（お手元の環境に合わせて調整してください）
    profile_path = "data/twitter_dataset/anonymous_topic_200_1h/False_Business_0.csv"

    # エージェントグラフの生成
    agent_graph = await generate_twitter_agent_graph(
        profile_path=profile_path,
        model=shared_model_manager,
        available_actions=available_actions,
    )

    # データベース設定
    db_path = "./data/twitter_simulation.db"
    os.environ["OASIS_DB_PATH"] = os.path.abspath(db_path)
    if os.path.exists(db_path):
        os.remove(db_path)

    # 環境の構築とリセット
    env = oasis.make(
        agent_graph=agent_graph,
        platform=oasis.DefaultPlatformType.TWITTER,
        database_path=db_path,
    )
    await env.reset()

    # シミュレーションの実行（例：最初のアクションを全エージェントで実施）
    print("シミュレーションを開始します...")
    actions = {
        agent: LLMAction()
        for _, agent in env.agent_graph.get_agents()
    }
    await env.step(actions)

    print(f"シミュレーション完了。結果は {db_path} に保存されました。")
    await env.close()

if __name__ == "__main__":
    asyncio.run(main())