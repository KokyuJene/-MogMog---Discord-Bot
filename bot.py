import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv
from difflib import SequenceMatcher
from collections import defaultdict
import asyncio
import datetime
from discord.ext import tasks

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)

EMOJIS = {
    'cross': '<:cross_1:1426764173458673674>',
    'check': '<:check_1:1426764161261633566>',
    'question': '<:q_1:1426770423755964527>'
}

server_settings = defaultdict(lambda: {
    'senden_channel_id': None, 
    'max_text': 0, 
    'max_text_senden': 0,
    'language': 'jp_mogmog',
    'admin_roles': [],
    'timeout_hours': 1
})

MESSAGES = {
    'jp_normal': {
        'no_permission': "このコマンドを実行する権限がありません",
        'invalid_channel': "有効なテキストチャンネルIDを指定してください",
        'not_text_channel': "テキストチャンネルを指定してください",
        'set_senden': "宣伝チャンネルを <#{channel_id}> に設定しました",
        'invalid_channel_id': "有効なチャンネルIDを指定してください",
        'invalid_length': "文字数は0以上を指定してください",
        'max_text_unlimited': "全チャンネルの最大文字数を無制限に設定しました",
        'max_text_set': "全チャンネルの最大文字数を {maxtext} 文字に設定しました",
        'max_text_senden_unlimited': "宣伝チャンネルの最大文字数を無制限に設定しました",
        'max_text_senden_set': "宣伝チャンネルの最大文字数を {maxtext_senden} 文字に設定しました",
        'set_language': "言語を `{language}` に設定しました",
        'specify_item': "設定する項目を指定してください",
        'too_long': "メッセージが長すぎます (制限: {limit}文字)",
        'similar_detected': "酷似した内容が検出されたので削除されました",
        'member_not_found': "メンバーが見つかりませんでした",
        'is_admin': "は管理者のためタイムアウトできません",
        'high_role': "の役職が高いためタイムアウトできません",
        'timeout_success': "が繰り返し違反したから、{hours}時間タイムアウトしました。",
        'timeout_error': "タイムアウト中にエラーが発生しました (HTTPエラー: {status})",
        'timeout_unexpected': "タイムアウト中に予期しないエラーが発生しました ({type})",
        'help_title': "mogmog Bot ヘルプ",
        'help_description': "宣伝チャンネルの管理と文字数制限を行うBotです。\n\n**コマンド一覧**\n`/set senden [ID]`: 宣伝チャンネルを設定\n`/set maxtext [数字]`: 全チャンネルの最大文字数\n`/set maxtext_senden [数字]`: 宣伝チャンネルの最大文字数\n`/set gengo [言語]`: Botの使用言語を変更\n`/set admin_role_add [ロール]`: 制限を回避するロールを追加\n`/set admin_role_remove [ロール]`: 回避ロールを削除\n`/set timeout [数字]`: タイムアウト時間を設定\n`/help`: このヘルプを表示\n\n\nhttps://github.com/KokyuJene/MogMog-Discordbot/blob/main/README.md"
    },
    'en_normal': {
        'no_permission': "You do not have permission to run this command.",
        'invalid_channel': "Please specify a valid text channel ID.",
        'not_text_channel': "Please specify a text channel.",
        'set_senden': "Set the advertisement channel to <#{channel_id}>.",
        'invalid_channel_id': "Please specify a valid channel ID.",
        'invalid_length': "Please specify a character count of 0 or more.",
        'max_text_unlimited': "Max characters for all channels set to unlimited.",
        'max_text_set': "Max characters for all channels set to {maxtext}.",
        'max_text_senden_unlimited': "Max characters for the advertisement channel set to unlimited.",
        'max_text_senden_set': "Max characters for the advertisement channel set to {maxtext_senden}.",
        'set_language': "Language set to `{language}`.",
        'specify_item': "Please specify an item to set.",
        'too_long': "Message is too long (Limit: {limit} characters).",
        'similar_detected': "Message deleted due to high similarity with previous messages.",
        'member_not_found': "Member not found.",
        'is_admin': " cannot be timed out because they are an administrator.",
        'high_role': " cannot be timed out because their role is too high.",
        'timeout_success': " has been timed out for {hours} hour(s) due to repeated violations.",
        'set_timeout': "Timeout duration set to {hours} hour(s).",
        'timeout_no_permission': "Missing permission to timeout.",
        'timeout_error': "An error occurred during timeout (HTTP Error: {status}).",
        'timeout_unexpected': "An unexpected error occurred during timeout ({type}).",
        'help_title': "mogmog Bot Help",
        'help_description': "A bot for managing advertisement channels and message length limits.\n\n**Commands**\n`/set senden [ID]`: Set advertisement channel\n`/set maxtext [number]`: Max chars for all channels\n`/set maxtext_senden [number]`: Max chars for advertisement channel\n`/set gengo [lang]`: Change bot language\n`/set admin_role_add [role]`: Add bypass role\n`/set admin_role_remove [role]`: Remove bypass role\n`/set timeout [number]`: Set timeout duration\n`/help`: Show this help\n\n\nhttps://github.com/KokyuJene/MogMog-Discordbot/blob/main/README.md"
    },
    'jp_mogmog': {
        'no_permission': "あなたが持っているコマンドを実行する権限をもぐもぐしちゃった...。",
        'invalid_channel': "テキストチャンネルIDの一部食べちゃった...。無効だね。",
        'not_text_channel': "テキストチャンネルを指定してね。",
        'set_senden': "宣伝チャンネルを <#{channel_id}> に設定したよ!",
        'invalid_channel_id': "有効なチャンネルIDを指定してね。",
        'invalid_length': "文字数は0以上を指定してね。",
        'max_text_unlimited': "全チャンネルの最大文字数を無制限に設定したよ!",
        'max_text_set': "全チャンネルの最大文字数を {maxtext} 文字に設定したよ!",
        'max_text_senden_unlimited': "宣伝チャンネルの最大文字数を無制限に設定したよ!",
        'max_text_senden_set': "宣伝チャンネルの最大文字数を {maxtext_senden} 文字に設定したよ!",
        'set_language': "言語を `{language}` に設定したよ!",
        'specify_item': "設定する項目を指定してね。",
        'too_long': "メッセージが長すぎるよ!もぐもぐしておくね!",
        'similar_detected': "酷似した内容を見つけたからもぐもぐしておいたよ!",
        'member_not_found': "メンバーをもぐもぐしちゃった...。",
        'is_admin': "は管理者だからなおさらもぐもぐできないよお...",
        'high_role': "の役職がお偉いからもぐもぐできないよお...",
        'timeout_success': "が繰り返し違反したから、{hours}時間もぐもぐしておいたよ!",
        'set_timeout': "タイムアウト時間を {hours} 時間に設定したよ!",
        'timeout_no_permission': "タイムアウト権限をもぐもぐしちゃった...。",
        'timeout_error': "タイムアウト中にエラーが発生したよ...。 (HTTPエラー: {status})",
        'timeout_unexpected': "タイムアウト中に予期しないエラーが発生したよ...。 ({type})",
        'admin_role_added': "管理ロールに <@&{role_id}> を追加したよ!",
        'admin_role_removed': "管理ロールから <@&{role_id}> を削除したよ!",
        'admin_role_not_found': "そのロールは管理ロールに登録されていないよ。",
        'admin_role_already_exists': "そのロールは既に登録されているよ。",
        'timeout_success': "が繰り返し違反したから、{hours}時間もぐもぐしておいたよ!",
        'set_timeout': "タイムアウト時間を {hours} 時間に設定したよ!",
        'help_title': "もぐもぐ Bot のへるぷ",
        'help_description': "宣伝チャンネルをもぐもぐ管理したり、文字数をおなかいっぱいに制限したりするBotだよ!\n\n**コマンドたち**\n`/set senden [ID]`: 宣伝チャンネルを決めるよ\n`/set maxtext [数字]`: みんなの最大文字数だよ\n`/set maxtext_senden [数字]`: 宣伝チャンネルの最大文字数だよ\n`/set gengo [言語]`: おしゃべりする言葉を決めるよ\n`/set admin_role_add [ロール]`: もぐもぐされない特別なロールを決めるよ\n`/set admin_role_remove [ロール]`: 特別なロールを普通に戻すよ\n`/set timeout [数字]`: もぐもぐタイム(休憩)の長さを決めるよ\n`/help`: このへるぷを見せるよ!\n\n\nhttps://github.com/KokyuJene/MogMog-Discordbot/blob/main/README.md"
    },
    'en_mogmog': {
        'no_permission': "I nom-nommed your permission to run this command... You don't have it.",
        'invalid_channel': "I ate part of the text channel ID... It's invalid now.",
        'not_text_channel': "Please point me to a text channel!",
        'set_senden': "Advertising channel set to <#{channel_id}>! *munch*",
        'invalid_channel_id': "Please give me a valid channel ID to snack on.",
        'invalid_length': "Character count must be 0 or more!",
        'max_text_unlimited': "Max characters for all channels is now unlimited! No more snacks!",
        'max_text_set': "Max characters for all channels set to {maxtext}! Anything more gets eaten!",
        'max_text_senden_unlimited': "Advertisement channel limit is now unlimited!",
        'max_text_senden_set': "Advertisement channel limit set to {maxtext_senden}!",
        'set_language': "Language set to `{language}`!",
        'specify_item': "What should I set? Please specify an item.",
        'too_long': "Message too long! I nom-nommed it for you!",
        'similar_detected': "This looks familiar... I've nom-nommed this duplicate message!",
        'member_not_found': "I couldn't find the member... maybe I ate them by mistake?",
        'is_admin': " is an admin! I can't nom-nom them, it's too spicy...",
        'high_role': " has such a high role... I can't possibly eat that!",
        'timeout_success': " broke the rules too much, so I've nom-nommed them for {hours} hour(s)!",
        'set_timeout': "Timeout duration set to {hours} hour(s)!",
        'timeout_no_permission': "I accidentally ate my own permission to timeout people...",
        'timeout_error': "Something went wrong while snacking... (HTTP Error: {status})",
        'timeout_unexpected': "An unexpected snack-time error occurred... ({type})",
        'admin_role_added': "Added <@&{role_id}> to admin roles! *crunch*",
        'admin_role_removed': "Removed <@&{role_id}> from admin roles!",
        'admin_role_not_found': "That role isn't in my admin list.",
        'admin_role_already_exists': "I'm already keeping an eye on that role!",
        'timeout_success': " broke the rules too much, so I've nom-nommed them for {hours} hour(s)!",
        'set_timeout': "Set timeout duration to {hours} hour(s)!",
        'help_title': "MogMog Bot Help (Munch Munch!)",
        'help_description': "I'm a bot that munch-munches on promotion channels and keeps everyone's tummy full with character limits!\n\n**Commands**\n`/set senden [ID]`: Pick a channel for me to munch-munch!\n`/set maxtext [number]`: Set the maximum size for everyone's tummy!\n`/set maxtext_senden [number]`: Set the maximum size for the promotion tummy!\n`/set gengo [lang]`: Choose how I talk!\n`/set admin_role_add [role]`: Pick a special role I won't eat!\n`/set admin_role_remove [role]`: Make a special role tasty again!\n`/set timeout [number]`: Set the length of my nap time (timeout)!\n`/help`: Show this help!\n\n\nhttps://github.com/KokyuJene/MogMog-Discordbot/blob/main/README.md"
    }
}

def get_msg(guild_id: int, key: str, **kwargs) -> str:
    lang = server_settings[guild_id]['language']
    lang_msgs = MESSAGES.get(lang, MESSAGES['jp_mogmog'])
    msg = lang_msgs.get(key, MESSAGES['jp_mogmog'].get(key, key))
    return msg.format(**kwargs)

user_history = defaultdict(lambda: defaultdict(lambda: {'messages': [], 'violations': 0, 'last_violation_at': None}))

guild_message_history = defaultdict(list)


def calculate_similarity(text1: str, text2: str) -> float:
    return SequenceMatcher(None, text1, text2).ratio()


@tasks.loop(hours=1)
async def update_status():
    await bot.wait_until_ready()
    guild_count = len(bot.guilds) # client ではなく bot に変更
    # 「○個のサーバーでもぐもぐ中」と表示
    game = discord.Game(f"{guild_count}個のサーバーでもぐもぐ中！")
    await bot.change_presence(status=discord.Status.online, activity=game)

# 2. Botの定義 (すでにある bot = commands.Bot を利用)
# (ここは既存のコードのままでOKですが、名前を bot に統一します)

@bot.event
async def on_ready():
    print(f'{bot.user.name} ({bot.user.id}) でログインしました')
    
    # ループを開始
    if not update_status.is_running():
        update_status.start()
    
    print('------')
    for name, emoji_str in EMOJIS.items():
        emoji_id = int(emoji_str.split(':')[-1].rstrip('>'))
        emoji = bot.get_emoji(emoji_id)
        if emoji:
            print(f'{name}絵文字: {emoji} ✓')
        else:
            print(f'{name}絵文字: ID {emoji_id} が見つかりません ✗')
    
    print('------')
    try:
        synced = await bot.tree.sync()
        print(f'{len(synced)}個のスラッシュコマンドを同期しました')
    except Exception as e:
        print(f'コマンド同期エラー: {e}')


def get_emoji(emoji_name: str) -> str:
    emoji_str = EMOJIS.get(emoji_name, '')
    emoji_id = int(emoji_str.split(':')[-1].rstrip('>'))
    emoji = bot.get_emoji(emoji_id)
    
    if emoji:
        return str(emoji)
    else:
        return {'cross': '❌', 'check': '✅', 'question': '❓'}.get(emoji_name, '')


@bot.tree.command(name="set", description="Bot設定コマンド")
@app_commands.describe(
    senden="宣伝チャンネルのID",
    maxtext="全チャンネルの最大文字数 (0で無制限)",
    maxtext_senden="宣伝チャンネルの最大文字数 (0で無制限)",
    gengo="言語設定 (jp_mogmog, jp_normal, en_mogmog, en_normal)",
    admin_role_add="管理ロールに追加するロール (IDまたはメンション)",
    admin_role_remove="管理ロールから削除するロール (IDまたはメンション)",
    timeout="タイムアウト時間 (時間単位)"
)
@app_commands.choices(gengo=[
    app_commands.Choice(name="jp_mogmog (Default)", value="jp_mogmog"),
    app_commands.Choice(name="jp_normal", value="jp_normal"),
    app_commands.Choice(name="en_mogmog", value="en_mogmog"),
    app_commands.Choice(name="en_normal", value="en_normal"),
])
async def set_command(
    interaction: discord.Interaction, 
    senden: str = None,
    maxtext: int = None,
    maxtext_senden: int = None,
    gengo: str = None,
    admin_role_add: discord.Role = None,
    admin_role_remove: discord.Role = None,
    timeout: int = None
):
    
    guild_id = interaction.guild_id
    
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message(
            f"{get_emoji('cross')} {get_msg(guild_id, 'no_permission')}",
            ephemeral=True
        )
        return
    
    messages = []
    
    if senden is not None:
        try:
            channel_id = int(senden)
            channel = interaction.guild.get_channel(channel_id)
            
            if channel is None:
                await interaction.response.send_message(
                    f"{get_emoji('cross')} {get_msg(guild_id, 'invalid_channel')}",
                    ephemeral=True
                )
                return
            
            if not isinstance(channel, discord.TextChannel):
                await interaction.response.send_message(
                    f"{get_emoji('cross')} {get_msg(guild_id, 'not_text_channel')}",
                    ephemeral=True
                )
                return
            
            server_settings[guild_id]['senden_channel_id'] = channel_id
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'set_senden', channel_id=channel_id)}")
            
        except ValueError:
            await interaction.response.send_message(
                f"{get_emoji('cross')} {get_msg(guild_id, 'invalid_channel_id')}",
                ephemeral=True
            )
            return
    
    if maxtext is not None:
        if maxtext < 0:
            await interaction.response.send_message(
                f"{get_emoji('cross')} {get_msg(guild_id, 'invalid_length')}",
                ephemeral=True
            )
            return
        
        server_settings[guild_id]['max_text'] = maxtext
        if maxtext == 0:
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'max_text_unlimited')}")
        else:
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'max_text_set', maxtext=maxtext)}")
    
    if maxtext_senden is not None:
        if maxtext_senden < 0:
            await interaction.response.send_message(
                f"{get_emoji('cross')} {get_msg(guild_id, 'invalid_length')}",
                ephemeral=True
            )
            return
        
        server_settings[guild_id]['max_text_senden'] = maxtext_senden
        if maxtext_senden == 0:
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'max_text_senden_unlimited')}")
        else:
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'max_text_senden_set', maxtext_senden=maxtext_senden)}")
    
    if gengo is not None:
        server_settings[guild_id]['language'] = gengo
        messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'set_language', language=gengo)}")
    
    if admin_role_add is not None:
        role_id = admin_role_add.id
        if role_id not in server_settings[guild_id]['admin_roles']:
            server_settings[guild_id]['admin_roles'].append(role_id)
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'admin_role_added', role_id=role_id)}")
        else:
            messages.append(f"{get_emoji('cross')} {get_msg(guild_id, 'admin_role_already_exists')}")
    
    if admin_role_remove is not None:
        role_id = admin_role_remove.id
        if role_id in server_settings[guild_id]['admin_roles']:
            server_settings[guild_id]['admin_roles'].remove(role_id)
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'admin_role_removed', role_id=role_id)}")
        else:
            messages.append(f"{get_emoji('cross')} {get_msg(guild_id, 'admin_role_not_found')}")
    
    if timeout is not None:
        if timeout <= 0:
            messages.append(f"{get_emoji('cross')} {get_msg(guild_id, 'invalid_length')}")
        else:
            server_settings[guild_id]['timeout_hours'] = timeout
            messages.append(f"{get_emoji('check')} {get_msg(guild_id, 'set_timeout', hours=timeout)}")
    
    if messages:
        await interaction.response.send_message('\n'.join(messages), ephemeral=True)
    else:
        await interaction.response.send_message(
            f"{get_emoji('question')} {get_msg(guild_id, 'specify_item')}",
            ephemeral=True
        )


@bot.tree.command(name="help", description="Botの使いかたを表示します")
async def help_command(interaction: discord.Interaction):
    guild_id = interaction.guild_id
    
    embed = discord.Embed(
        title=get_msg(guild_id, 'help_title'),
        description=get_msg(guild_id, 'help_description'),
        color=discord.Color.blue(),
        timestamp=discord.utils.utcnow()
    )
    embed.set_footer(text=bot.user.name, icon_url=bot.user.display_avatar.url)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    
    if not message.guild:
        return
    
    guild_id = message.guild.id
    settings = server_settings[guild_id]
    
    if message.author.guild_permissions.administrator:
        await bot.process_commands(message)
        return
    
    admin_roles = settings.get('admin_roles', [])
    if any(role.id in admin_roles for role in message.author.roles):
        await bot.process_commands(message)
        return
    
    message_length = len(message.content)
    is_senden_channel = settings['senden_channel_id'] and message.channel.id == settings['senden_channel_id']
    
    if is_senden_channel and settings['max_text_senden'] > 0:
        if message_length > settings['max_text_senden']:
            try:
                await message.delete()
                await message.channel.send(
                    f"{get_emoji('cross')} <@{message.author.id}> {get_msg(guild_id, 'too_long', limit=settings['max_text_senden'])}"
                )
                return
            except discord.errors.Forbidden:
                print(f"メッセージ削除権限がありません: {message.guild.name}")
            except Exception as e:
                print(f"メッセージ削除エラー: {e}")
    
    elif settings['max_text'] > 0:
        if message_length > settings['max_text']:
            try:
                await message.delete()
                await message.channel.send(
                    f"{get_emoji('cross')} <@{message.author.id}> {get_msg(guild_id, 'too_long', limit=settings['max_text'])}"
                )
                return
            except discord.errors.Forbidden:
                print(f"メッセージ削除権限がありません: {message.guild.name}")
            except Exception as e:
                print(f"メッセージ削除エラー: {e}")
    
    if not settings['senden_channel_id']:
        await bot.process_commands(message)
        return
    
    if not is_senden_channel:
        await bot.process_commands(message)
        return
    
    user_id = message.author.id
    
    history = user_history[guild_id][user_id]
    
    guild_history = guild_message_history[guild_id]
    
    is_similar = False
    for past_message in guild_history:
        similarity = calculate_similarity(message.content, past_message)
        if similarity >= 0.8:
            is_similar = True
            break
    
    if is_similar:
        try:
            await message.delete()
        except discord.errors.Forbidden:
            print(f"メッセージ削除権限がありません: {message.guild.name}")
            await bot.process_commands(message)
            return
        except Exception as e:
            print(f"メッセージ削除エラー: {e}")
            await bot.process_commands(message)
            return
        
        await message.channel.send(f"{get_emoji('cross')} {get_msg(guild_id, 'similar_detected')}")
        
        now = discord.utils.utcnow()
        last_violation = history.get('last_violation_at')
        
        if last_violation and (now - last_violation).total_seconds() > 1800:
            history['violations'] = 1
        else:
            history['violations'] += 1
            
        history['last_violation_at'] = now
        
        if history['violations'] >= 5:
            try:
                member = message.guild.get_member(user_id)
                if not member:
                    print(f"メンバーが見つかりません: {user_id}")
                    await message.channel.send(
                        f"{get_emoji('cross')} {get_msg(guild_id, 'member_not_found')}"
                    )
                else:
                    if member.guild_permissions.administrator:
                        print(f"管理者のためタイムアウトをスキップ: {member.name}")
                        await message.channel.send(
                            f"{get_emoji('cross')} <@{user_id}>{get_msg(guild_id, 'is_admin')}"
                        )
                    else:
                        bot_member = message.guild.get_member(bot.user.id)
                        if bot_member.top_role <= member.top_role:
                            print(f"役職が上または同等のためタイムアウトできません: {member.name}")
                            await message.channel.send(
                                f"{get_emoji('cross')} <@{user_id}>{get_msg(guild_id, 'high_role')}"
                            )
                        else:
                            hours = settings.get('timeout_hours', 1)
                            until = discord.utils.utcnow() + datetime.timedelta(hours=hours)
                            await member.timeout(until, reason='宣伝チャンネルでの繰り返し違反')
                            await message.channel.send(
                                f"{get_emoji('cross')} <@{user_id}>{get_msg(guild_id, 'timeout_success', hours=hours)}"
                            )
                            print(f"タイムアウト成功: {member.name} (until: {until})")
            except discord.errors.Forbidden as e:
                print(f"タイムアウト権限エラー: {e}")
                await message.channel.send(
                    f"{get_emoji('cross')} {get_msg(guild_id, 'timeout_no_permission')}"
                )
            except discord.errors.HTTPException as e:
                print(f"タイムアウトHTTPエラー: {e}")
                await message.channel.send(
                    f"{get_emoji('cross')} {get_msg(guild_id, 'timeout_error', status=e.status)}"
                )
            except Exception as e:
                print(f"タイムアウト予期しないエラー: {type(e).__name__}: {e}")
                await message.channel.send(
                    f"{get_emoji('cross')} {get_msg(guild_id, 'timeout_unexpected', type=type(e).__name__)}"
                )
            
            history['violations'] = 0
    else:
        history['messages'].append(message.content)
        if len(history['messages']) > 5:
            history['messages'].pop(0)
        
        guild_history.append(message.content)
        if len(guild_history) > 50:
            guild_history.pop(0)
    
    await bot.process_commands(message)




if __name__ == '__main__':
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print('エラー: DISCORD_TOKENが設定されていません')
    else:
        bot.run(token)
