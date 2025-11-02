import discord
from discord.ext import commands
import datetime

class RoleManagement(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='assign_role_by_age')
    @commands.has_permissions(manage_roles=True)
    async def assign_role_by_age(self, ctx, role: discord.Role, days: int, dry_run: bool = True):
        """Assigns a role to members who have been in the server for a certain number of days.
        Use dry_run=False to actually apply the changes.
        """

        now = datetime.datetime.now(datetime.timezone.utc)
        count = 0
        messages = []  # Store messages to send in bulk

        for member in ctx.guild.members:
            joined_delta = now - member.joined_at
            if joined_delta.days >= days:
                if dry_run:
                    messages.append(f'Dry Run: Would assign role {role.name} to {member.name}')
                else:
                    try:
                        await member.add_roles(role, reason=f'Account older than {days} days')
                        messages.append(f'Assigned role {role.name} to {member.name}')
                    except discord.Forbidden:
                        messages.append(f'Insufficient permissions to assign role to {member.name}')
                    except Exception as e:
                        messages.append(f'Error assigning role to {member.name}: {e}')
                count += 1

        # Send messages in chunks to avoid exceeding message length limit
        chunk_size = 10  # Adjust chunk size as needed
        for i in range(0, len(messages), chunk_size):
            await ctx.send('\n'.join(messages[i:i + chunk_size]))

        await ctx.send(f'Processed {len(ctx.guild.members)} members.  {count} members matched criteria. Dry run is {dry_run}.')


    @commands.command(name='remove_role_by_age')
    @commands.has_permissions(manage_roles=True)
    async def remove_role_by_age(self, ctx, role: discord.Role, days: int, dry_run: bool = True):
        """Removes a role from members who have been in the server for LESS than a certain number of days.
        Use dry_run=False to actually apply the changes.
        """

        now = datetime.datetime.now(datetime.timezone.utc)
        count = 0
        messages = []

        for member in ctx.guild.members:
            joined_delta = now - member.joined_at
            if joined_delta.days < days and role in member.roles:
                if dry_run:
                    messages.append(f'Dry Run: Would remove role {role.name} from {member.name}')
                else:
                    try:
                        await member.remove_roles(role, reason=f'Account younger than {days} days')
                        messages.append(f'Removed role {role.name} from {member.name}')
                    except discord.Forbidden:
                        messages.append(f'Insufficient permissions to remove role from {member.name}')
                    except Exception as e:
                        messages.append(f'Error removing role from {member.name}: {e}')
                count += 1

        # Send messages in chunks to avoid exceeding message length limit
        chunk_size = 10  # Adjust chunk size as needed
        for i in range(0, len(messages), chunk_size):
            await ctx.send('\n'.join(messages[i:i + chunk_size]))

        await ctx.send(f'Processed {len(ctx.guild.members)} members. {count} members matched criteria. Dry run is {dry_run}.')


async def setup(bot):
    await bot.add_cog(RoleManagement(bot))
