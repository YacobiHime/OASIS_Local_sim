import asyncio
import os

from camel.models import ModelFactory, ModelManager
from camel.types import ModelPlatformType
import oasis
from oasis import (ActionType, LLMAction, generate_twitter_agent_graph)

async def main():
    # vLLMサーバーの設定
    vllm_model = ModelFactory.create(
        model_platform=ModelPlatformType.VLLM,
        model_type="qwen-3.5",
        url="http://localhost:8000/v1",
    )

    shared_model_manager = ModelManager(
        models=[vllm_model],
        scheduling_strategy='round_robin',
    )

    # Twitter環境の標準アクションを取得
    available_actions = ActionType.get_default_twitter_actions()

    # プロフィールデータの読み込み
    profile_path = "data/twitter_dataset/anonymous_topic_200_1h/False_Business_0.csv"

    # エージェントグラフの生成
    agent_graph = await generate_twitter_agent_graph(
        profile_path=profile_path,
        model=shared_model_manager,
        available_actions=available_actions,
    )

    # データベースの初期化
    db_path = "./data/experiment_5_agents.db"
    os.environ["OASIS_DB_PATH"] = os.path.abspath(db_path)
    if os.path.exists(db_path):
        os.remove(db_path)

    # 環境の作成
    env = oasis.make(
        agent_graph=agent_graph,
        platform=oasis.DefaultPlatformType.TWITTER,
        database_path=db_path,
    )

    await env.reset()

    # 先頭の5人（ID: 0, 1, 2, 3, 4）のアクションを実行
    print("5人のエージェントによるシミュレーションを開始します...")
    actions = {
        agent: LLMAction()
        for _, agent in env.agent_graph.get_agents([0, 1, 2, 3, 4])
    }

    # 1ステップ実行（エージェントが投稿、いいね、フォローなどを判断）
    await env.step(actions)

    print(f"シミュレーションが完了しました。結果は {db_path} に保存されました。")
    await env.close()

if __name__ == "__main__":
    asyncio.run(main())