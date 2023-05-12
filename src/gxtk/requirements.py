import os


def get_env_from_requirements(requirements, basename=True):
    if not requirements:
        return '<No requirements>'
    else:
        env_path = requirements[0].get('environment_path')
        if not env_path:
            return '<No env>'
        else:
            return os.path.basename(env_path) if basename else env_path


def get_channel_str_from_requirements(requirements):
    channels = requirements[0].get('dependency_resolver').get('ensure_channels').split(',')
    return ' '.join([f'-c {channel}' for channel in channels])


def get_requirement_str_for_tool_id(galaxy_instance, tool_id, include_env=False):
    requirements = galaxy_instance.tools.requirements(tool_id)
    if not requirements:
        print('No requirements for %s' % tool_id)
        return
    return_str = get_req_str_from_requirements(requirements)
    if include_env:
        return_str += get_env_from_requirements(requirements)
    return return_str


def get_req_str_from_requirements(requirements):
    return ' '.join(['%s=%s' % (r['name'], r['version']) for r in requirements])

def show_requirements(galaxy_instance, args):
    print(get_requirement_str_for_tool_id(galaxy_instance, args.tool_id))

def show_env(galaxy_instance, args):
    requirements = galaxy_instance.tools.requirements(args.tool_id)
    print(get_env_from_requirements(requirements))

def get_tool_ids_from_env_name(galaxy_instance, args):
    toolbox = galaxy_instance.tool_dependencies.summarize_toolbox()
    tool_ids = []
    for dependency_set in toolbox:
        status = dependency_set.get('status')
        if status and status[0].get('model_class') == 'MergedCondaDependency':
            if os.path.basename(status[0].get('environment_path')) == args.conda_env_name:
                tool_ids = dependency_set.get('tool_ids')
                break
    if tool_ids:
        for t in sorted(tool_ids):
            print(t)
    else:
        print(f'No tools found with env name {args.conda_env_name}')